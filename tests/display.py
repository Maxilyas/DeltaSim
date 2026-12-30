"""The window and its controller across mock client sessions: first install, saved files of older
versions, two characters, pages, fights, settings, the front page and the verdict contract.

Each session is a new Lua machine, as after a login. Add --zip <archive> to test a release.
--make-save rebuilds tests/saved_0182.lua, saved_0231.lua and saved_0261.lua by running those sources from Git."""
import subprocess,sys
from pathlib import Path
import modules,ui
from lupa.lua51 import LuaRuntime

OLD={"0182":("0.18.2","295f62bb27b45a70e928f16b69a12a76a7fbddf8"),"0231":("0.23.1","76773d8c7632142630259b00e6085a817e81a459")}
# The last version in which a Paladin had one way to be played.
OLD_PALADIN=("0.26.1","cbf76576ae397905192309d113daa6061c19a4d7")
HELPERS=ui.read("tests/display.lua")

def session(token="ROGUE",saved=None,first=False,guid="Mock-1",level=60,source=None,after=None):
    """A logged-out client. first: the saved file is the one given, or none at all. Without it the file
    comes from 0.23 and had chosen the nine tabs (tests/mock.lua). source reads the addon of another revision."""
    if source:
        vm=LuaRuntime(unpack_returned_tuples=True)
        vm.execute(ui.read("tests/mock.lua"))
        if token!="ROGUE":vm.execute('function UnitClass()return "Localized","%s" end'%token)
        for f in source("DeltaSim/DeltaSim.toc").splitlines():
            if f.endswith(".lua"):vm.execute(source("DeltaSim/"+f),name=f)
        for f in ("tests/loot_mock.lua","tests/auto_mock.lua"):vm.execute(ui.read(f),name=f)
    else:
        vm=modules.load(token,after)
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
local V,L=S.verdict,S.loot
assert(DeltaSimDB.lootAuto and not DeltaSimDB.detailed and not S.frame and S.live)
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
 assert(first:find((V.phrase(best,nil,true)),1,true) and first:find(best.delta<0 and "-%d+[%d,]* DPS|r$" or "+%d+[%d,]* DPS|r$"),body)
 -- One place of two: the picture of the piece that is worn there, or the name of the place.
 local worn=best.old.id and DeltaSimCatalog.items[best.old.id].icon
 assert(#item.slots==1 or first:lower():find("icons\\\\"..tostring(worn):lower()..":",1,true) or first:find(DeltaSimProfiles.slotNames[v.slot],1,true),body)
 assert(body:find("À [%d,]+ DPS près, avec tes réglages") and not body:find("combats",1,true) and not body:find("±",1,true),body)
 -- Shift adds the precision, the enchant used, the reasons and the context.
 function IsShiftKeyDown()return true end
 mockEvent("MODIFIER_STATE_CHANGED","LSHIFT",1)
 local long=tip:body()
 assert(mockSaid(long):find("^[^±]*Personnalisé · ± [%d,]+ DPS") and mockSaid(long):find("[%+%-][%d,]+ %%") and not mockTold(long,"combats") and not mockTold(long,"niv. 63"),long)
 assert(mockTold(long,(V.phrase(v.rows[v.best],nil,true))) and mockTold(long,V.amount(v)),long)
 function IsShiftKeyDown()return false end
 mockEvent("MODIFIER_STATE_CHANGED","LSHIFT",0)
 -- The lines added for the detail are emptied. The setting keeps them without holding Shift.
 assert(tip:body():gsub("\\n+$","")==body)
 DeltaSimDB.detailed=true;S.auto.refresh();assert(tip:body()==long);DeltaSimDB.detailed=nil;S.auto.refresh()
 tip:Hide()
end
assert(not S.frame)
local calls=engineCalls
SlashCmdList.DELTASIM("");mockDrain(60000)
assert(S.frame:IsShown() and not S.lastDrawError and S.results and not S.busy)
local v=assert(S.essentialModel())
-- The comparisons of the bags played this outfit more often than its total: the best known number stands here and on the character.
local known=S.worth();assert(known.n>=DeltaSimDB.iterations and math.abs(known.dps-S.results.dps)<6)
assert(v.page==1 and v.unit=="DPS" and v.value==known.dps and v.level==60 and v.class=="Voleur")
assert(v.subtitle:find(known.n.." combats",1,true),v.subtitle)
assert(#v.contexts>=3 and v.contexts[1].label=="Solo" and v.contexts[1].tip:find("niveau 60",1,true) and v.contexts[3].tip:find("niveau 63",1,true) and v.action and v.action.run and not v.reset)
for _,slot in ipairs(DeltaSimProfiles.slots) do
 local data=v.slots[slot]
 assert(data.id==S.live.gear[slot] and (not data.id or data.inventory==slot) and not data.changed)
end
assert(seen("Ton équipement") and notices()==0,"a new player has nothing to be told")
''')
    cmds=checked_layout(vm,"first install")
    assert any(c.k=="model" for c in cmds)
    saved=logout(vm)
    again=session(saved=saved)
    run(again,ROGUE_LOGIN+'''
local S=DeltaSim
SlashCmdList.DELTASIM("");mockDrain(60000)
assert(S.essentialModel().page==1 and seen("Ton équipement") and notices()==0)
''')
    print("First install: no notice, verdict on the tooltip before the window, model and reconnection OK")
    return saved

def switched_off():
    """What weakens a boss is on until the player turns it off. It stays off after a reconnection."""
    vm=session(first=True)
    run(vm,ROGUE_LOGIN+'''
local S=DeltaSim;local names={"sunder","curseOfRecklessness","curseOfElements","giftOfArthas"}
for _,name in ipairs(names) do assert(DeltaSimDB.target[name]==true,name) end
SlashCmdList.DELTASIM("");S.essential.lab("target");S.Draw()
local room=S.workshop.rooms.prep;local n=0
S.essential.lab("prep");S.Draw()
for _,name in ipairs(names) do room.toggle({debuff=name});n=n+1 end
for _,name in ipairs(names) do assert(not DeltaSimDB.target[name],name) end
assert(n==4);S.profile()
''')
    again=session(saved=logout(vm))
    run(again,ROGUE_LOGIN+'''
for _,name in ipairs({"sunder","curseOfRecklessness","curseOfElements","giftOfArthas"}) do assert(not DeltaSimDB.target[name],name.." is back") end
assert(DeltaSim.profile().error==nil)
''')
    print("Switched off: the four debuffs of a boss stay off after a reconnection OK")

def skyborne():
    """The client has one word for the two Skyborne peoples. The faction tells which one, for every class, and a sheet that
    was kept under that word by an older version is read again."""
    for token in ("ROGUE","HUNTER","WARRIOR","MAGE","DRUID"):
        for faction,people in (("Alliance","HighOrderSkyborne"),("Horde","WindshaperSkyborne")):
            vm=session(token,first=True);g=vm.globals();g.token,g.faction,g.people=token,faction,people
            run(vm,'''
function UnitRace() return "Skyborne","Skyborne" end
function UnitFactionGroup() return faction,faction end
if token~="ROGUE" then function GetTalentInfo() return nil end;C_Traits=nil;C_SpecializationInfo=nil end
mockEvent("ADDON_LOADED","DeltaSim")
local builds=token=="ROGUE" and DeltaSimPresets or DeltaSimClasses.active.builds
if builds[1] then if token=="ROGUE" then DeltaSimDB.talentString=builds[1].code else DeltaSimDB.characters={["Mock-1"]={talentString=builds[1].code}} end end
assert(DeltaSim.read())
local S=DeltaSim
assert(S.live.race==people and S.sheet.race==people,tostring(S.live.race).." "..tostring(S.sheet.race))
S.state.sheet.race="Skyborne";S.state.saved={{race="Skyborne",gear={}}}
S.stale=true;assert(S.read());assert(S.sheet.race==people and S.state.saved[1].race==people,S.sheet.race)
local p=S.profile()
for _,w in ipairs(p.warnings or {}) do assert(w~=S.texts["warn.race"],w) end
''')
    print("Skyborne: the people of each faction, for every class, and the sheets kept before OK")

def kept_total():
    """The total of the last session comes back at the sign-in, before any fight, even though the client writes some numbers of
    the saved file with fewer digits than they have."""
    vm=session(first=True)
    run(vm,ROGUE_LOGIN+'''
SlashCmdList.DELTASIM("");mockDrain(400000)
assert(DeltaSim.worth() and DeltaSim.worth().n>=60)
-- A number that needs seventeen digits: the parts of a statistic seldom fall right.
DeltaSim.state.worth.list[1].profile.agility=DeltaSim.state.worth.list[1].profile.agility
''')
    worth=vm.eval("DeltaSim.worth().dps")
    exact=logout(vm)
    short=run(vm,'''
local write=string.format
local function digits(f,v,...) if f=="%.17g" then return write("%.14g",v) end return write(f,v,...) end
string.format=digits;local s=serialize(DeltaSimDB);string.format=write;return s''')
    assert(short!=exact)
    for name,saved in (("exact",exact),("rounded",short)):
        again=session(saved=saved)
        run(again,'''mockBags[0]={};mockEvent("ADDON_LOADED","DeltaSim");assert(DeltaSim.read())''')
        back=again.eval("DeltaSim.worth() and DeltaSim.worth().dps")
        assert back and abs(back-worth)<1e-6 and again.globals().engineCalls==0,(name,back,worth)
        # The numbers in memory are the exact ones again: nothing takes them for another character.
        run(again,'''mockEvent("PLAYER_ENTERING_WORLD");for i=1,40 do advance() end;assert(DeltaSim.worth().n>=60)''')
    print("Kept total: back at the sign-in without a fight, from exact and from rounded numbers OK")

def installs():
    two_characters(first_install())

def logout(vm):
    return run(vm,'mockEvent("PLAYER_LOGOUT");return serialize(DeltaSimDB)')

def two_characters(saved):
    """Each character keeps its sheet, its outfits and its followed pieces. The settings belong to the account."""
    first=session(saved=saved)
    run(first,ROGUE_LOGIN+'''
local S,M=DeltaSim,DeltaSimProfiles
SlashCmdList.DELTASIM("");mockDrain(60000)
S.workshop.change(function(b) M.equip(b,16,19019) end);mockFinish();S.workshop.rooms.sets.keep("À moi")
S.insights.toggle(19019);DeltaSimDB.windowScale=.9
''')
    saved=logout(first)
    other=session(saved=saved,guid="Mock-2")
    run(other,ROGUE_LOGIN+'''
local S=DeltaSim
SlashCmdList.DELTASIM("");mockDrain(60000)
assert(S.state==DeltaSimDB.characters["Mock-2"] and S.state~=DeltaSimDB.characters["Mock-1"])
assert(S.sheet.gear[16]==S.live.gear[16] and not S.state.saved and not S.insights.has(19019) and DeltaSimDB.windowScale==.9)
S.insights.toggle(8250)
''')
    saved=logout(other)
    back=session(saved=saved)
    run(back,ROGUE_LOGIN+'''
local S=DeltaSim
SlashCmdList.DELTASIM("");mockDrain(60000)
assert(S.sheet.gear[16]==19019 and S.workshop.trying() and S.results.gain and #S.state.saved==1 and S.state.saved[1].name=="À moi")
assert(S.insights.has(19019) and not S.insights.has(8250) and DeltaSimDB.characters["Mock-2"].wishes[8250])
''')
    print("Two characters: one sheet, one list of outfits and of followed pieces each, settings shared OK")

# The same steps run on the old sources when a fixture is built and on the current ones in the test.
LOGINS={"0182":'''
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
''',"0231":'''
mockBags[0]={mockItem(17068),mockItem(8250),mockItem(18821)}
mockEvent("ADDON_LOADED","DeltaSim")
local d=DeltaSimDB
if not d.characters then d.talentString=DeltaSimPresets[3].code;d.duration=45;d.durationVariation=0;d.iterations=60 end
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
local S,M=DeltaSim,DeltaSimProfiles
local tip=GameTooltip
tip:hover(mockBags[0][1]);mockDrain(60000)
local body=tip:body()
tip:Hide()
SlashCmdList.DELTASIM("");mockDrain(60000)
local first=not S.state.wishes
if first then
 -- A player who had chosen the nine tabs, with a piece on trial, an outfit kept, fights measured and settings of its own.
 SlashCmdList.DELTASIM("expert")
 assert(M.equip(S.sheet,16,19019));M.toggleBuff(S.sheet,"battleShout");S.changed()
 S.insights.toggle(8250);S.insights.toggle(17068)
 local copy=M.copy(S.sheet);copy.name="Avec la lame";S.state.saved={copy}
 S.review.dps,S.review.seconds="812,5","90";S.review.manual()
 S.review.dps,S.review.seconds="640","45";S.review.manual()
 S.context.apply("dungeon");S.state.showUnreleased=true
 d.questPopup=false;d.reminders=false;d.windowScale=.9;d.lootPopup=true;d.budget=8
 S.planner.open(1);S.planner.query="8250";S.planner.run();mockDrain(60000)
 S.simulate(false,true);mockDrain(60000)
end
'''}
REPORT='''
local rows={}
for _,item in ipairs(S.loot.bags) do
 local r=S.auto.cached(item.key)
 rows[item.key]={n=r.n,dps=r.dps}
 for j,row in ipairs(r.rows) do rows[item.key][j]={row.slot,row.delta,row.margin} end
end
mockEvent("PLAYER_LOGOUT")
return serialize({saved=DeltaSimDB,dps=S.results.dps,samples=S.results.iterations,rows=rows,body=body})
'''

# A Paladin of 0.26.1: at level 60 he fights, with the weights of Holy Shock, a piece on trial without one buff, an outfit
# kept and a road. His other character levels with most of his points in the Holy tree.
PALADIN='''
local x=DeltaSim.class.builds[1]
function UnitName()return "Elara" end
if mockLevel==60 then worn,sealed=x.gear,x.ench else worn,sealed={[1]=3836,[3]=4705,[5]=273035,[16]=13042},{} end
function GetInventoryItemID(unit,slot)return worn[slot] end
function GetInventoryItemLink(unit,slot)if worn[slot] then return mockItem(worn[slot],sealed[slot]) end end
mockBags[0]=mockLevel==60 and {mockItem(12082),mockItem(11926),mockItem(15062)} or {mockItem(7759),mockItem(9889,0,12735)}
mockEvent("ADDON_LOADED","DeltaSim")
local d=DeltaSimDB
if not d.characters then d.duration=45;d.durationVariation=0;d.iterations=60;d.characters={["Mock-1"]={talentString=x.code},["Mock-2"]={talentString="5532001502-5"}} end
mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
local S,M=DeltaSim,DeltaSimProfiles
local body=""
SlashCmdList.DELTASIM("");mockDrain(60000)
if not S.state.wishes then
 S.insights.toggle(8250)
 if mockLevel==60 then
  S.toggleMode(true);S.class.ep.select(S.class.profiles[2]);S.toggleMode(false)
  S.companion.choose(S.companion.builds()[2]);S.context.apply("dungeon")
 end
 assert(M.equip(S.sheet,mockLevel==60 and 3 or 5,mockLevel==60 and 12082 or 7759));if mockLevel==60 then M.toggleBuff(S.sheet,"battleShout") end;S.changed()
 local copy=M.copy(S.sheet);copy.name=mockLevel==60 and "DPS" or "HEAL";S.state.saved={copy}
 if mockLevel==60 then S.simulate(false,true);mockDrain(60000) end
end
'''
def paladin_save():
    sys.path.insert(0,"tools")
    import eol
    version,commit=OLD_PALADIN
    def last(path):return subprocess.check_output(["git","show",commit+":"+path]).decode("utf-8-sig")
    vm=session("PALADIN",source=last,first=True);vm.execute(PALADIN);saved=logout(vm)
    vm=session("PALADIN",source=last,first=True,saved=saved,guid="Mock-2",level=39);vm.execute(PALADIN);saved=logout(vm)
    vm=session("PALADIN",source=last,first=True,saved=saved)
    eol.write("tests/saved_0261.lua","-- Saved variables of two Paladins, written by the v"+version+" sources ("+commit[:7]+") in the mock client, and what the same\n"
        "-- sources produce when the first one comes back. Rebuild with python tests/display.py --make-save.\n"
        "return {saved="+saved+",\nrelog="+vm.execute(PALADIN+REPORT)+"}\n",crlf=True)
    print("tests/saved_0261.lua rebuilt from",commit[:7])

def make_save():
    paladin_save()
    import eol
    for name,(version,commit) in OLD.items():
        def old(path):
            return subprocess.check_output(["git","show",commit+":"+path]).decode("utf-8-sig")
        first=session(source=old,first=True)
        first.execute(LOGINS[name]+REPORT)
        saved=first.eval("serialize(DeltaSimDB)")
        second=session(source=old,saved=saved,first=True)
        two=second.execute(LOGINS[name]+REPORT)
        text=("-- Saved variables written by the v"+version+" sources ("+commit[:7]+") in the mock client, and what\n"
              "-- the same sources produce at the next login. Rebuild with python tests/display.py --make-save.\n"
              "return {saved="+saved+",\nrelog="+two+"}\n")
        eol.write("tests/saved_%s.lua"%name,text,crlf=True)
        print("tests/saved_%s.lua rebuilt from"%name,commit[:7])

# What 0.23 wrote in the file of a character that had chosen the nine tabs.
CHOSEN='DeltaSimDB.displayDefault,DeltaSimDB.sanctuary="essential","told";DeltaSimDB.characters["Mock-1"].display="expert";DeltaSimDB.characters["Mock-1"].sanctuary=true'
def old_save(name,change=""):
    """The file of an older version: the same sheet, outfits, followed pieces, fights, settings and
    numbers, one window, said once. Nothing of the old display stays in the file."""
    vm=session(first=True)
    vm.globals().fixture=vm.execute(ui.read("tests/saved_%s.lua"%name))
    vm.execute("DeltaSimDB=DeltaSimProfiles.copy(fixture.saved);"+change)
    vm.globals().report=vm.execute("return "+vm.execute(LOGINS[name]+REPORT))
    run(vm,'''
local S=DeltaSim
local old,new=fixture.relog,report
assert(notices()==1 and S.essentialModel().page==1 and seen("Ton équipement"),notices())
-- The same fights with another draw: since 0.24 the engine does not deal chance in the same order. What the old
-- version found stays within the noise of both.
local spread=S.results.stdev*math.sqrt(1/new.samples+1/old.samples)
assert(new.samples==old.samples and math.abs(new.dps-old.dps)<3.5*spread,new.dps.." vs "..old.dps)
local n=0
for key,rows in pairs(old.rows) do
 local found=assert(new.rows[key],key)
 assert(#found==#rows,key)
 for j,was in ipairs(rows) do
  local slot,delta,margin=unpack(found[j])
  assert(slot==was[1] and math.abs(delta-was[2])<=1.5*(margin+was[3]),key.." "..slot..": "..delta.." instead of "..was[2]);n=n+1
 end
end
assert(n>=5,n)
local state,was=new.saved.characters["Mock-1"],old.saved.characters["Mock-1"]
for _,k in ipairs({"sheet","saved","wishes","reviews","imported","talentString","poisonMH","poisonOH","showUnreleased","ignored"}) do
 local d=difference(state[k] or false,was[k] or false,k);assert(not d,d)
end
local gone={displayDefault=true,sanctuary=true}
-- Since 0.33 a fight of 15, 30 or 45 seconds lasts five more or less (UI.lua), once.
local exact=old.saved.durationVariation==0 and ({[15]=true,[30]=true,[45]=true})[old.saved.duration]
if exact then assert(new.saved.durationVariation==5);gone.durationVariation=true end
for k,v in pairs(old.saved) do if k~="characters" and not gone[k] then local d=difference(v,new.saved[k],k);assert(not d,d) end end
for k in pairs(new.saved) do assert(old.saved[k]~=nil or k=="window" or k=="goalsAuto" or k=="lengths" or ({simple=1,hinted=1,tips=1,beta=1,questPopup=1,lootPopup=1,reminders=1})[k],k) end
assert(new.saved.window==24 and new.saved.displayDefault==nil and new.saved.sanctuary==nil)
assert(state.display==nil and state.sanctuary==nil and state.plannerMemo==nil and S.state.wishes[8250])
-- Said once: neither when the window opens again nor at the next login.
S.frame:Hide();SlashCmdList.DELTASIM("");mockDrain(60000);assert(notices()==1)
SlashCmdList.DELTASIM("expert");S.stop();assert(S.essential.page==5 and S.workshop.room=="pieces" and notices()==1)
''')
    if name=="0182":
        run(vm,'''
local d,state=DeltaSimDB,DeltaSim.state
assert(#state.saved==1 and state.saved[1].name=="Raid sans cri" and not state.sheet.buffs.battleShout)
assert(d.target.armor==3400 and d.target.count==2 and d.duration==120 and d.budget==8)''')
    else:
        run(vm,'''
local d,S=DeltaSimDB,DeltaSim
local state=S.state
assert(state.sheet.gear[16]==19019 and S.live.gear[16]~=19019 and S.workshop.trying() and state.saved[1].gear[16]==19019 and state.saved[1].name=="Avec la lame")
assert(#state.reviews==2 and state.reviews[1].dps==640 and state.reviews[2].dps==812.5 and S.insights.has(17068) and state.showUnreleased)
assert(d.questPopup==false and d.reminders==false and d.windowScale==.9 and d.duration==45 and d.target.level==62 and d.budget==8 and d.customContext)
-- They are all within reach of the new window.
SlashCmdList.DELTASIM("bilan");assert(seen("813") or seen("812"));assert(seen("640"))
SlashCmdList.DELTASIM("tenues");S.workshop.rooms.sets.view="list";S.Draw();assert(seen("Avec la lame"));S.stop()
''')
    saved=logout(vm)
    again=session(first=True,saved=saved)
    again.execute(LOGINS[name])
    run(again,'assert(notices()==0 and DeltaSim.essentialModel() and #DeltaSim.state.saved==1)')
    print("Saved file of",OLD[name][0],change and "changed by 0.23" or "","· same sheet, outfits, pieces, fights, settings and numbers, told once OK")

def old_paladins():
    """Two Paladins of 0.26.1, when the class had one way to be played: nothing of theirs moves, and each has a role."""
    vm=session("PALADIN",first=True)
    vm.globals().fixture=vm.execute(ui.read("tests/saved_0261.lua"))
    vm.execute("DeltaSimDB=DeltaSimProfiles.copy(fixture.saved)")
    vm.globals().report=vm.execute("return "+vm.execute(PALADIN+REPORT))
    run(vm,'''
local S,H=DeltaSim,DeltaSim.companion
local old,new=fixture.relog,report
-- Fights and nothing else, with the numbers of before.
assert(S.roles.now.key=="retribution" and S.engine=="mana" and S.unit=="DPS" and not S.ep and notices()==0)
local spread=S.results.stdev*math.sqrt(1/new.samples+1/old.samples)
assert(new.samples==old.samples and math.abs(new.dps-old.dps)<3.5*spread,new.dps.." vs "..old.dps)
for key,rows in pairs(old.rows) do
 for j,was in ipairs(rows) do
  local slot,delta,margin=unpack(assert(new.rows[key],key)[j])
  assert(slot==was[1] and math.abs(delta-was[2])<=1.5*(margin+was[3]),key.." "..slot..": "..delta.." instead of "..was[2])
 end
end
for who,was in pairs(old.saved.characters) do
 local state=new.saved.characters[who]
 for _,k in ipairs({"sheet","saved","wishes","reviews","imported","talentString","gearProfile"}) do
  local now=DeltaSimProfiles.copy(state[k]) or false
  -- The sheet says which engine it is for since a class can have a role that does not fight.
  if k=="sheet" then assert(who~="Mock-1" or now.engine=="mana");now.engine=nil end
  -- Read again once, the second version of a sheet holds nothing else that is new (M.migrate).
  for _,b in ipairs(k=="sheet" and {now} or k=="saved" and now or {}) do if who=="Mock-1" then assert(b.dpsVersion==2,k);b.dpsVersion=1 end end
  local d=difference(now,was[k] or false,k);assert(not d,who..": "..tostring(d))
 end
 assert(state.role==nil)
end
assert(S.workshop.trying() and S.sheet.gear[3]==12082 and not S.sheet.buffs.battleShout and S.state.saved[1].name=="DPS")
-- His destination stays in the file. At level 60 the talents speak, not a road kept from the lower levels.
assert(S.roles.why=="talents" and S.state.road.code==old.saved.characters["Mock-1"].road.code)
-- The weights he had chosen for the points.
S.toggleMode(true);assert(S.ep and S.ep.profile().key=="HolyShock" and S.unit=="EP" and S.profile().score);S.toggleMode(false)
assert(S.unit=="DPS" and S.sheet.gear[3]==12082)
''',"0.26.1, level 60")
    saved=logout(vm)
    # The other one levels with most of his points in the Holy tree: he heals, and says otherwise in one click.
    vm=session("PALADIN",first=True,saved=saved,guid="Mock-2",level=39)
    vm.execute(PALADIN)
    run(vm,'''
local S=DeltaSim
assert(S.roles.now.key=="holy" and S.roles.why=="talents" and not S.engine and not S.ep and S.unit=="" and notices()==0)
assert(S.workshop.trying() and S.sheet.gear[5]==7759 and S.state.saved[1].name=="HEAL" and S.state.saved[1].gear[5]==7759 and S.state.wishes[8250])
E=S.essential;for page=1,5 do E.navigate(page);S.Draw();assert(not S.lastDrawError and not seen(" DPS"),S.lastDrawError or page) end
S.roles.choose("retribution");mockDrain(60000);assert(S.roles.why=="chosen" and S.state.saved[1].name=="HEAL" and S.sheet.gear[5]==7759)
S.roles.choose(nil);assert(S.roles.now.key=="holy")
-- With a destination: the page of WoWSims gave that build other talents on 23 December 2026. The one that he kept stays as it was, a
-- destination of his own, and still says that he fights.
local road=DeltaSimProfiles.copy(DeltaSimDB.characters["Mock-1"].road);S.state.road=road;assert(road.name=="Horion sacré" and not road.role)
S.read();assert(S.roles.now.key=="retribution" and S.roles.why=="road" and S.companion.target().code==road.code and S.companion.target().name=="Horion sacré" and not road.role)
-- With the talents of today: the same build has a role now, and the name of today. The list knows it.
for _,p in ipairs(DeltaSimPresets) do if p.style=="holy_shock" then assert(p.code~=road.code);road=DeltaSimProfiles.copy(road);road.code=p.code;S.state.road=road;break end end
S.read();assert(S.roles.now.key=="retribution" and S.roles.why=="road")
SlashCmdList.DELTASIM("talents");S.workshop.rooms.talents.view="list";S.Draw()
assert(S.state.road.role=="retribution" and S.state.road.name==S.texts["build.PALADIN.shock"])
local on,odd=0,0
for _,c in ipairs(S.layout()) do if c.text==S.texts["road.chosen"] then on=on+1 elseif c.text=="Horion sacré" then odd=odd+1 end end
assert(on==1 and odd==0,on.." "..odd)
''',"0.26.1, level 39")
    # A healer at level 60, whom 0.26.1 made fight and whose road was that of a fighter.
    vm=session("PALADIN",first=True)
    vm.globals().fixture=vm.execute(ui.read("tests/saved_0261.lua"))
    vm.execute('''DeltaSimDB=DeltaSimProfiles.copy(fixture.saved)
local s=DeltaSimDB.characters["Mock-1"]
for _,b in ipairs(DeltaSim.class.builds) do if b.role=="holy" then s.talentString=b.code;for _,x in ipairs({s.sheet,s.imported,s.saved[1]}) do x.talents=DeltaSimCharacter.ParseTalentString(b.code) end end end''')
    vm.execute(PALADIN)
    run(vm,'''
local S=DeltaSim
assert(S.roles.now.key=="holy" and S.roles.why=="talents" and S.engine=="caster" and S.unit=="HPS" and S.sheet.engine=="caster" and not S.ep and not S.lastDrawError)
-- What was on trial was there for its fights: he starts from what he wears. What he kept is still in the file.
assert(S.same(S.sheet.gear,S.live.gear) and S.state.saved[1].name=="DPS" and not seen("DPS"))
S.roles.choose("retribution");mockDrain(60000);S.simulate(false,true);mockDrain(60000)
assert(S.engine=="mana" and S.results and S.results.dps>0 and seen("DPS"))
-- His outfit, in the list where he left it.
SlashCmdList.DELTASIM("tenues");S.workshop.rooms.sets.view="list";S.Draw();assert(not S.lastDrawError);local kept=false
for _,c in ipairs(S.layout()) do kept=kept or c.text=="DPS" end;assert(kept)
''',"0.26.1, a healer at level 60")
    print("Saved file of",OLD_PALADIN[0],"· two Paladins and a healer: a role for each, same sheet, outfits, road, weights, fights and numbers OK")

TOUR='''
-- Every page, every room, the settings and the real fights, one after the other.
function visits()
 local E,W=DeltaSim.essential,DeltaSim.workshop
 local list={}
 local function add(name,fn) list[#list+1]={name,fn} end
 for page=1,4 do add("page "..page,function() E.navigate(page) end) end
 for slot in pairs({[1]=1,[11]=1,[16]=1}) do add("slot "..slot,function() E.navigate(1);E.pickSlot(slot) end) end
 for i=1,4 do add("settings "..i,function() E.navigate(4);E.settings=i end) end
 for _,room in ipairs(W.order) do if W.useful(room) then add("room "..room,function() E.lab(room) end) end end
 add("real fights",function() E.navigate(3);E.real=true end)
 add("list",function() E.navigate(1) end)
 return list
end
'''

def round_trip():
    """Looking around changes nothing: the sheet, the bags, the settings and the results are the ones left behind."""
    vm=session()
    run(vm,TOUR+ROGUE_LOGIN+'''
local S,M=DeltaSim,DeltaSimProfiles
local W,L=S.workshop,S.loot
DeltaSimDB.iterations=60
SlashCmdList.DELTASIM("");mockDrain(60000)
S.insights.toggle(8250)
W.change(function(b) M.equip(b,16,19019);M.toggleBuff(b,"battleShout") end);mockDrain(60000)
S.state.saved={M.copy(S.sheet)}
L.open(1);L.select(L.bags[1]);mockDrain(60000)
-- A hover may refine a noisy comparison. Let it finish before the picture.
for _,item in ipairs(L.bags) do GameTooltip:hover(item.link);mockDrain(60000) end;GameTooltip:Hide()
local function picture() S.state.reviews=S.state.reviews or {};return {db=M.copy(DeltaSimDB),sheet=M.copy(S.sheet),live=M.copy(S.live),seed=S.seed,past=#S.past} end
-- On trial the total is the one of the worn equipment and the difference.
local before,results,bags=picture(),S.results,{}
local total=S.essentialModel().value;assert(math.abs(total-(S.worth().dps+results.gain))<1e-9 and not S.worth().rough)
for j,item in ipairs(L.bags) do bags[j]=item.result end
for _,q in ipairs(visits()) do
 q[2]();S.Draw();assert(not S.lastDrawError,q[1]);for i=1,40 do advance() end
 local d=difference(before,picture());assert(not d,q[1]..": "..tostring(d))
 assert(S.results==results and S.essentialModel().value==total,q[1])
end
mockDrain(60000)
for j,item in ipairs(L.bags) do assert(item.result==bags[j],j) end
local tip=GameTooltip;tip:hover(L.bags[1].link);assert(tip:body():find("DPS",1,true) and not S.busy)
''')
    print("Looking around: sheet, trial, preparation, favorites, saves, results and comparisons untouched OK")

MID_RUN='''
local S,M=DeltaSim,DeltaSimProfiles
local L,E=S.loot,S.essential
DeltaSimDB.iterations=1000
SlashCmdList.DELTASIM("auto off")
local out={}
-- To the settings, to the goals and back in the middle of a calculation.
local function flip(steps)
 if not toggle then return end
 for i=1,steps do advance() end
 assert(S.busy,"nothing running at the change")
 local progress=S.progress
 E.navigate(4);S.Draw();assert(S.busy and S.progress==progress)
 for i=1,3 do advance() end
 E.navigate(2);S.Draw();E.navigate(1);S.Draw();assert(S.busy)
end
SlashCmdList.DELTASIM("");flip(1);mockDrain(60000)
out.dps,out.stdev,out.n=S.results.dps,S.results.stdev,S.results.iterations
L.open(1);L.bags[1].result=nil;L.select(L.bags[1]);flip(1);mockDrain(60000)
assert(L.bags[1].result.n==60)
L.calculate(L.bags[1],1000);flip(2);mockDrain(60000)
out.rows={}
for j,row in ipairs(L.bags[1].result.rows) do out.rows[j]={row.delta,row.margin,row.dps,L.bags[1].result.n} end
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
assert(#a.rows==2 and a.n==1000)
assert(DeltaSim.same(a,b),difference(a,b))
''')
    print("Another page during a sheet series and two comparisons: no interruption, identical results and calls OK")

ONE='''
local S,M=DeltaSim,DeltaSimProfiles
local L,V,E,W,B=S.loot,S.verdict,S.essential,S.workshop,S.bench
SlashCmdList.DELTASIM("");mockDrain(60000)
assert(not W.trying() and (S.ep~=nil)==(useEP==true))
local pieces,checked=W.rooms.pieces,0
S.state.showUnreleased=true
local function near(a,b) return math.abs(a-b)<1e-8 end
for _,item in ipairs(L.bags) do
 for _,slot in ipairs(item.slots) do
  SlashCmdList.DELTASIM("atelier");pieces.pick(slot,"item");pieces.filter="all";pieces.query=tostring(item.id);S.Draw();mockDrain(60000)
  local q;for _,one in ipairs(pieces.rows) do if one.id==item.id and one.suffix==item.suffix then q=one end end
  local function row() for _,r in ipairs(V.current(item).rows) do if r.slot==slot then return r end end end
  local r=row()
  -- What cannot be worn there is refused at both places. An enchant that does not follow stops the bags
  -- alone: the workshop tries the piece without it.
  assert(q and ((r.delta~=nil)==(not q.error) or r.cause=="enchant" and q.value),item.name.." "..slot)
  if r.delta and not q.value.same then
   -- The list of pieces and the tooltip say the number of the bags.
   E.open(item);local pick=S.essentialModel().selected
   assert(pick.item==item);for _,one in ipairs(pick.rows) do if one.slot==slot then assert(one.delta==r.delta and one.margin==r.margin) end end
   DeltaSimDB.detailed=true;GameTooltip:hover(item.link);local body=GameTooltip:body();GameTooltip:Hide();DeltaSimDB.detailed=nil
   assert(r.status=="equal" or body:find(V.amount(r),1,true),V.amount(r).." not in "..body)
   -- The workshop stops earlier when a few fights settle it. After as many fights, it is the same number.
   local n=r.samples
   if not S.ep and n~=q.value.n then L.calculate(item,q.value.n);mockFinish();r=row() end
   assert(near(r.delta,q.value.delta) and near(r.value,q.value.dps) and r.samples==(not S.ep and q.value.n or nil),item.name)
   -- The bags choose between two places and widen their margin, a list of one place does not.
   if not S.ep then
    local _,jobs=L.plan(item)
    local job;for _,one in ipairs(item.result.rows) do if one.slot==slot then job=jobs[one.index] end end
    local a,b=DeltaSimEngine.Run(jobs[1],r.samples,S.seed).samples,DeltaSimEngine.Run(job,r.samples,S.seed).samples
    assert(near(q.value.margin,select(2,S.pairedDiff(a,b,r.samples))) and near(r.margin,select(2,S.pairedDiff(a,b,r.samples,#jobs-1))),item.name)
    if n>r.samples then L.calculate(item,n);mockFinish() end
   end
   checked=checked+1
  end
 end
end
return checked
'''
def one_number(token,ep):
    """The bags, the tooltip, the list and the workshop give one number for a piece, whatever the class and the method."""
    vm=session(token)
    vm.globals().useEP=ep
    n=run(vm,(ROGUE_LOGIN if token=="ROGUE" else CLASS_LOGIN)+ONE)
    assert n>=2,n
    print(token,"EP" if ep else "DPS","· bags, tooltip, list and workshop agree on",n,"comparisons OK")

CLASS_LOGIN='''
local x=DeltaSim.class.builds[1]
function UnitName()return "Elara" end
function GetInventoryItemID(unit,slot)return x.gear[slot] end
function GetInventoryItemLink(unit,slot)if x.gear[slot] then return mockItem(x.gear[slot],x.ench[slot]) end end
mockBags[0]={mockItem(12082),mockItem(11926),mockItem(15062),mockItem(17075)}
DeltaSimDB={duration=45,durationVariation=0,iterations=60,
 characters={["Mock-1"]={talentString=x.code,useEP=useEP or nil}}}
mockEvent("ADDON_LOADED","DeltaSim");mockEvent("PLAYER_ENTERING_WORLD");mockDrain(200000)
'''

NAVIGATION='''
local S,M=DeltaSim,DeltaSimProfiles
local L,P,E,W,T=S.loot,S.planner,S.essential,S.workshop,S.texts
DeltaSimDB.iterations=60
SlashCmdList.DELTASIM("essentiel");mockDrain(60000)
local function model() S.Draw();assert(not S.lastDrawError,S.lastDrawError);return assert(S.essentialModel()) end
local v=model()
-- Équipement: the sentence counts the clear gains of the bags, and the list starts with them.
local gains=0
for _,item in ipairs(L.bags) do local r=S.verdict.current(item);if r.direction=="gain" and not r.partial then gains=gains+1 end end
assert(v.page==1 and v.value==S.results.dps and v.selected and v.selected.focus.direction=="gain" and #v.items==6 and v.items[6].free and v.source==1)
local places=0;for _ in pairs(v.hold.better) do places=places+1 end
assert(gains>0 and #v.hold.gains==gains and places<=gains and v.sub:find(places>1 and "^Tu as mieux pour "..places.." emplacements" or "^Tu as mieux pour un emplacement"),v.sub)
for _,item in ipairs(L.bags) do
 local other=S.verdict.current(item)
 if other.direction=="gain" and not other.partial then assert(other.delta<=v.items[1].verdict.delta) end
end
-- The character wears the answer: an arrow where something better is owned, a question where it is close.
for _,slot in ipairs(M.slots) do
 local m=v.marks[slot]
 assert((m.mark=="up")==(v.hold.better[slot]~=nil) and (m.mark==nil or m.mark=="up" or m.mark=="same" or m.mark=="check") and m.fn and not m.lit and not m.dim and not m.selected,slot)
 -- The arrow comes with the piece that it speaks of, its name and its number.
 local e=v.hold.better[slot]
 assert((m.better and m.better.id)==(e and e.id) and (not e or m.tip:find(S.text("page.slotOwn",e.name),1,true)==1 and m.tip:match("^%C*"):find("DPS",1,true) and e.verdict.delta>0),slot.." "..tostring(m.tip))
 for _,other in ipairs(v.hold.gains) do assert(not e or other.verdict.slot~=slot or other.verdict.delta<=e.verdict.delta) end
end
-- Gains first, both hands kept, and a try on the simulated sheet only.
local last=1
for _,e in ipairs(v.items) do
 if not e.free then
  local r=({gain=1,uncertain=2,loss=5,equal=4})[e.verdict.direction] or 6
  if e.verdict.partial then r=2 end
  assert(r>=last,e.name);last=r
 end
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
assert(v.action.label=="Essayer sans l’équiper")
local talents,buffs,wornGear=M.copy(S.sheet.talents),M.copy(S.sheet.buffs),M.copy(S.live.gear)
press("Essayer sans l’équiper");mockDrain(60000)
v=model()
assert(v.page==1 and S.sheet.gear[slot]==17068 and S.live.gear[slot]~=17068 and S.same(S.live.gear,wornGear))
assert(v.slots[slot].changed and v.slots[slot].slot==slot and not v.slots[slot].inventory and v.gear[slot]==17068 and v.marks[slot].tried.id==17068)
assert(v.reset and v.value==S.results.dps and v.gain==S.results.gain and v.gain>0 and seen(T["sheet.tried"]) and seen(T["bar.trying"]) and #v.trial.items==1 and v.action.label==T["action.mine"])
-- Back to the worn equipment. Talents and preparation are not reset.
M.toggleBuff(S.sheet,"battleShout");S.changed();S.simulate(false,true);mockDrain(60000)
buffs=M.copy(S.sheet.buffs)
press("Reprendre ma tenue");mockDrain(60000)
v=model()
assert(S.sheet.gear[slot]==S.live.gear[slot] and not v.reset and v.slots[slot].inventory==slot and not v.gain and seen(string.format(T["bar.worn"],"DPS")))
assert(S.same(S.sheet.talents,talents) and S.same(S.sheet.buffs,buffs) and not S.sheet.buffs.battleShout and v.value==S.results.dps)
-- One slot: a click on the character shows what is owned for it, a second click goes back.
E.pickSlot(16);v=model()
assert(v.page==1 and v.chart and v.chart.slot==16 and v.title=="Main droite" and v.marks[16].selected and not v.items)
assert(#v.chart.options>0 and v.chart.selected and v.chart.selected.tier==0 and v.back)
assert(v.chart.options[1].own and v.chart.options[1].id==S.live.gear[16] and not v.chart.selected.own)
for _,o in ipairs(v.chart.options) do assert(o.own or o.verdict.slot==16 and o.value.delta>0,o.name) end
press("Équipement");v=model();assert(v.items and not v.chart)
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
-- Every number of a piece: it goes on the sheet, and the workshop opens on its place.
press("Mes sacs");for _,e in ipairs(model().items) do if e.id==17068 then e.open() end end;v=model();slot=v.selected.focus.slot
press(T["items.numbers"]);v=model()
assert(v.page==5 and W.room=="pieces" and W.slot()==slot and S.sheet.gear[slot]==17068 and v.trying and v.reset and v.undo and v.marks[slot].selected)
mockFinish();assert(S.results.gain and seen(T["bar.trying"]));S.bench.close()
-- A click on the character chooses the place to work on, whatever the room.
press(T["room.talents"]);clickAt(40,120);assert(W.room=="pieces" and W.slot()==1)
press(T["home.restore"]);mockFinish();assert(not W.trying() and S.sheet.gear[slot]==S.live.gear[slot])
-- A link in the chat opens the list on that piece, whatever the page.
E.navigate(4);SlashCmdList.DELTASIM("butin "..mockItem(18821));mockDrain(60000);v=model()
assert(v.page==1 and v.source==2 and v.selected.id==18821 and v.selected.focus.delta)
-- A sheet that cannot be simulated names what to fix and opens the right room.
local kept=M.copy(S.sheet.talents)
S.sheet.talents={};S.sheet.needsTalents=true;S.changed()
v=model()
assert(v.value==nil and v.missing:find("talents",1,true) and v.repair.label=="Choisir mes talents")
press("Choisir mes talents")
assert(model().page==5 and W.room=="talents")
S.sheet.talents=kept;S.sheet.needsTalents=nil;S.changed()
SlashCmdList.DELTASIM("essentiel");mockDrain(60000)
assert(S.essentialModel().page==1 and S.essentialModel().value)
'''

def navigation():
    vm=session()
    run(vm,ROGUE_LOGIN+NAVIGATION)
    for page in (1,2,3,4):
        run(vm,'DeltaSim.essential.navigate(%d);mockDrain(200000)'%page)
        checked_layout(vm,"page %d"%page)
    for slot in (1,11,13,16,17,18):
        run(vm,'DeltaSim.essential.enter(1);DeltaSim.essential.pickSlot(%d);mockDrain(60000)'%slot)
        checked_layout(vm,"slot %d"%slot)
    print("Main window: list, one slot, both hands, try and reset, sources, bank, every number, repair OK")

CONTEXTS='''
local S,M=DeltaSim,DeltaSimProfiles
local X=S.context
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
 for _,c in ipairs(v.contexts) do assert(c.tip:find("armure",1,true) and c.on==(({Solo="solo",Donjon="dungeon",Raid="raid",Autre="custom"})[c.label]==X.current().key),c.label) end
 press(({"Solo","Donjon","Raid","Autre"})[step]);mockDrain(60000)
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
-- The scenarios of Insights and the named contexts are the same settings.
S.insights.preset(1);assert(X.current().key=="raid")
S.insights.preset(2);assert(X.current().key=="dungeon")
S.insights.preset(3);assert(X.current().key=="solo")
S.insights.preset(4);assert(X.current().key=="custom")
d.followTarget=true;assert(X.current().key=="custom" and X.current().follow)
'''

SETTINGS='''
local S,M=DeltaSim,DeltaSimProfiles
local E,W=S.essential,S.workshop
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
local windows={"lootPopup","questPopup","reminders"}
for _,k in ipairs(windows) do d[k]=true end
press("Réglages");assert(S.essentialModel().page==4 and seen("Que doit dire DeltaSim, et quand ?"))
-- One switch for the three windows that open by themselves, and each one alone.
flip("Accompagne-moi",function() return d.lootPopup==true and d.questPopup==true and d.reminders==true end)
for _,q in ipairs({{"Butin","lootPopup"},{"Quêtes","questPopup"},{"Niveaux","reminders"}}) do
 press(q[1]);for _,k in ipairs(windows) do assert((d[k]==true)==(k~=q[2]),k) end
 assert(not row("Accompagne-moi").on);press(q[1]);assert(row("Accompagne-moi").on)
end
d.bagMarks=true;flip("Flèches sur les objets",function() return d.bagMarks~=false end)
local on=d.lootAuto
press("Dans les infobulles");assert(d.lootAuto==not on);press("Dans les infobulles");assert(d.lootAuto==on);mockDrain(60000)
-- The fights are those of /dsim contexte. The player's own encounter comes back.
press("Mon combat")
for _,q in ipairs({{"Oui",true},{"Non",false},{"Auto",nil}}) do press(q[1]);assert(S.state.raids==q[2]);for _,o in ipairs(row("Conseiller des raids").options) do assert(o.on==(o.label==q[1])) end end
local own=M.copy(d.target);d.target.armor=4100;S.encounter.normalize(d);S.changed()
assert(S.context.current().key=="custom" and seen("Autre"))
for _,q in ipairs({{"Solo","solo"},{"Donjon","dungeon"},{"Raid","raid"},{"Autre","custom"}}) do
 press(q[1]);assert(S.context.current().key==q[2] and S.essentialModel().page==4);mockDrain(60000);assert(S.results and not S.busy)
end
assert(d.target.armor==4100);d.target=own;S.encounter.normalize(d);S.changed()
-- What is on screen: size of every window, the character window, the followed goal, the tooltips.
press("Affichage")
d.docked,d.tracker=true,true
flip("Accrocher à la fenêtre du personnage",function() return S.dock.wanted() end)
flip("Objectif à l’écran",function() return d.tracker~=false end)
press("Complète");assert(d.detailed==true);press("Courte");assert(not d.detailed and not d.tips);press("Avec les stats");assert(not d.detailed and d.tips=="stats")
for _,q in ipairs({{"80 %",.8},{"130 %",1.3},{"100 %",1}}) do press(q[1]);assert(d.windowScale==q[2]) end
press("Calcul")
press("1000");assert(d.iterations==1000);press("500");assert(d.iterations==500);press("200");assert(d.iterations==200)
assert(d.goalsAuto==false);press("Chercher où trouver mieux");assert(d.goalsAuto==true);press("Chercher où trouver mieux");assert(d.goalsAuto==false)
press("Douce");assert(d.budget==3);press("Rapide");assert(d.budget==8);press("Normale");assert(d.budget==5)
press("Fixe");assert(d.durationVariation==0);press("± 5 s");assert(d.durationVariation==5)
local seed=S.seed;press("Rejouer");assert(S.seed~=seed and S.busy);mockDrain(60000);assert(S.results)
-- What comes later is shown on demand, and the fight and the preparation open in their rooms.
press("Mon combat");press("Contenu à venir");assert(S.state.showUnreleased and S.planner.defaultPhase()==0);press("Contenu à venir");assert(not S.state.showUnreleased)
for _,q in ipairs({{"Adversaire","target"},{"Préparation","prep"}}) do
 press("Réglages");press("Mon combat");row(q[1]).options[1].run();S.Draw();assert(S.essential.page==5 and W.room==q[2] and not S.lastDrawError,q[1])
end
-- Leaving the settings never leaves them open behind another page.
press("Réglages");press("Objectifs");assert(S.essentialModel().page==2)
press("Réglages");SlashCmdList.DELTASIM("sacs");assert(S.essentialModel().page==1)
-- The window opens again where it was closed.
press("Réglages");S.frame:Hide();SlashCmdList.DELTASIM("");mockDrain(60000);assert(S.essentialModel().page==4)
'''

def settings():
    vm=session()
    run(vm,ROGUE_LOGIN+SETTINGS)
    for i in range(1,5):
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
    print("Settings: every switch, fight, size, precision and method, rooms reachable, nothing left open OK")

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
  if not S.loot.scanned then assert(title=="DeltaSim regarde ce que contiennent tes sacs.",title) end
  if open>0 then assert(not title:find("Rien de mieux dans tes sacs",1,true) and not title:find("Rien à comparer",1,true),title.." with "..open.." open") end
  if title~=last then states[#states+1]=title.." ("..open..")";last=title end
  if not S.busy and open==0 then break end
 end
end
assert(#states>=2 and states[1]=="N encore à comparer. (5)" and last=="Tu as mieux pour un emplacement.",table.concat(states," > "))
''')
    # Nothing better, nothing comparable, comparisons switched off, talents missing.
    for bags,before,title in (("mockItem(8250)","","Rien de mieux dans tes sacs"),("","","Rien à comparer"),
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
assert(v.unit=="EP" and v.value==S.profile().score and v.subtitle:find(S.ep.profile().name,1,true) and seen("EP avec ta tenue"))
-- A fight means nothing to points: nothing to choose, or the roles of a class that has several.
assert(S.roles.list and #v.contexts==#S.roles.list and v.contexts[1].label==S.roles.now.name and v.contexts[1].on or not S.roles.list and not v.contexts)
local d=DeltaSimProfiles.copy(DeltaSimDB.target)
SlashCmdList.DELTASIM("contexte raid")
assert(S.same(d,DeltaSimDB.target))
GameTooltip:hover(mockBags[0][1]);mockDrain(60000)
local body=GameTooltip:body()
assert(body:find(" EP",1,true) and body:find("sans combat simulé",1,true) and not body:find("DPS",1,true) and not body:find("±",1,true) and not body:find("combats",1,true),body)
function IsShiftKeyDown()return true end
mockEvent("MODIFIER_STATE_CHANGED","LSHIFT",1)
body=GameTooltip:body()
assert(not body:find("±",1,true) and not body:find("combats",1,true) and body:find("Les effets spéciaux ne comptent pas.",1,true),body)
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
    parallel.run("display",[("one_number",(t,ep)) for t,ep in (("ROGUE",False),("HUNTER",False),("HUNTER",True),("PALADIN",False),("PALADIN",True),("WARRIOR",False),("WARRIOR",True))]+
        [("old_save",("0182",)),("old_save",("0182",CHOSEN)),("old_save",("0231",)),("old_paladins",())]+
        [(name,()) for name in ("installs","round_trip","change_during_calculation","navigation","front_page","immediate_client","settings","contexts","examples","switched_off","skyborne","kept_total")])
    print("The window across sessions OK")
