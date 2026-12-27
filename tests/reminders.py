"""Pieces already owned that became wearable, or that were forgotten. Add --zip <archive> to test a release."""
import sys
import display,progression,quests,ui

SETUP=progression.SETUP+'''
-- The pieces alone. The other lines of the card, talents, techniques and places, are in tests/leveling.py.
DeltaSim.companion.lines=function(from,to,fn) fn({}) end
C_PlayerInfo={CanUseItem=function(id) if cannot[id] then return false end;return DeltaSimLevels[id]==nil or DeltaSimLevels[id]<=mockLevel end}
cannot={}
for _,name in ipairs({"EquipItemByName","UseContainerItem","PickupContainerItem"}) do _G[name]=function() error(name.." called by the addon") end end
function shown() return DeltaSim.reminderFrame and DeltaSim.reminderFrame:IsShown() or false end
function rounded(v)
 local a=math.abs(v)
 local n=a>=9.95 and math.floor(a+.5) or math.floor(a*10+.5)/10
 return (v<0 and "-" or "+")..(string.format("%g",n):gsub("%.",","))
end
function texts()
 local S=DeltaSim
 assert(shown() and not S.reminderError,tostring(S.reminderError))
 local t,hits={},{}
 local width,height=S.reminders.size(#S.reminders.rows)
 for _,c in ipairs(S.reminderLayout(S.reminders.rows)) do
  assert(c.x>=0 and c.y>=0 and c.x+c.w<=width+.01 and c.y+c.h<=height+.01,c.k)
  if c.k=="label" then t[#t+1]=(c.text:gsub("|cff%x%x%x%x%x%x",""):gsub("|r","")) end
  if c.k=="hit" then
   for _,o in ipairs(hits) do assert(c.x>=o.x+o.w or o.x>=c.x+c.w or c.y>=o.y+o.h or o.y>=c.y+c.h,"overlapping clicks") end
   hits[#hits+1]=c
  end
 end
 return "\\n"..table.concat(t,"\\n").."\\n"
end
function has(text) return texts():find("\\n"..text.."\\n",1,true)~=nil end
function ids() local t={} for _,e in ipairs(DeltaSim.reminders.rows) do t[#t+1]=e.id end return table.concat(t," ") end
function levelUp(level,late)
 if not late then mockLevel=level end
 mockEvent("PLAYER_LEVEL_UP",level)
end
function settle() for i=1,200 do advance() end;mockDrain(200000) end
function said(text) local n=0 for _,l in ipairs(printed) do if l:find(text,1,true) then n=n+1 end end return n end
'''

def session(level,gear,bags,token="ROGUE",saved=None):
    vm=display.session(token,first=saved is None,level=level,saved=saved)
    vm.execute(SETUP,name="reminder setup")
    vm.execute("worn=%s;mockBags[0]=%s"%(gear,bags))
    return vm

def picture(vm,name):
    if not ui.FONTS:return
    quests.bind(vm)
    r=ui.s.reminders
    ui.draw(None,name,strict=True,commands=list(ui.s.reminderLayout(r.rows).values()),dims=r.size(len(r.rows)),scale=2)

def ordering():
    vm=display.session()
    vm.execute('''
local O,D=DeltaSim.reminders.order,DeltaSim.quests.dominates
local function e(key,slot,gap,new,kind,...)
 local list={}
 for j,p in ipairs({...}) do list[j]={key=p[1],delta=p[2]} end
 return {key=key,slot=slot,gap=gap,new=new,kind=kind or "gain",list=list}
end
local function keys(list)
 local before=serialize(list);local first,others=O(list,D);local t={}
 for _,x in ipairs(first) do t[#t+1]=x.key end;if #others>0 then t[#t+1]="|" end;for _,x in ipairs(others) do t[#t+1]=x.key end
 assert(serialize(list)==before);return table.concat(t," ")
end
assert(keys({e("old",5,9),e("new",7,1,true)})=="new old")
assert(keys({e("trade",16,9,true,"trade",{"dps",3}),e("gain",7,1,true)})=="gain trade")
assert(keys({e("small",7,2),e("wide",9,8)})=="wide small")
-- The weaker of two pieces for one slot disappears. Another merit is only counted: one piece for a place, two for the rings.
assert(keys({e("a",7,2,true,"gain",{"agi",2}),e("b",7,3,true,"gain",{"agi",4},{"sta",1})})=="b")
assert(keys({e("a",7,2,true,"gain",{"agi",2}),e("b",7,3,true,"gain",{"sta",9})})=="b | a")
assert(keys({e("a",11,2,true,"gain",{"agi",2}),e("b",12,3,true,"gain",{"agi",4})})=="b a")
assert(keys({e("a",7,2,true,"trade",{"agi",2}),e("b",7,3,true,"gain",{"agi",4})})=="b | a")
assert(keys({e("a",13,2),e("b",14,3),e("c",13,1),e("d",11,4),e("e",7,5)})=="e d b a | c")
assert(keys({})=="")
''',name="ordering")
    print("Order: new first, trade-offs after gains, weaker duplicate removed, pure OK")

def level_up():
    # 23: Brawler Gloves become wearable. 26: Vendetta. The tunic is already worn.
    vm=session(22,"{[16]=1935,[17]=14151,[5]=2041,[8]=1121,[10]=4768,[11]=1156}","{mockItem(720),mockItem(776),mockItem(1978),mockItem(8250),mockItem(118)}")
    vm.execute('''
login()
local S=DeltaSim
local R=S.reminders
-- Wolfclaw Gloves are wearable since 22 and better: one line at login, no window.
assert(not shown() and said("dépasse ce que tu portes. /dsim oublis")==1 and engineCalls==0)
S.read();settle();assert(said("dépasse ce que tu portes")==1,"told once a session")
levelUp(23)
for i=1,40 do advance() end
assert(not shown(),"the level animation keeps the screen for two seconds")
settle()
assert(shown() and has("Niveau 23 : 1 nouvelle pièce, 1 oubliée") and has("À porter maintenant"),texts())
assert(R.rows[1].id==720 and R.rows[1].new and has("Brawler Gloves") and has("+8 Force") and has("+2 Endurance, 2 autres") and has("Nouveau   Mains, sac à dos"),texts())
-- The gloves already wearable are for the same place: counted, not listed.
assert(R.others[1].id==1978 and not R.others[1].new and not ids():find("1978") and has("+ 1 autre pièce dans tes sacs"),texts())
for _,e in ipairs(R.rows) do assert(e.id==720 or not e.new) end
assert(not ids():find("776") and not ids():find("8250") and not ids():find("118"))
''')
    picture(vm,"rappel-23")
    vm.execute('''
local S,R=DeltaSim,DeltaSim.reminders
-- Same words as the tooltip: what counts at once and with Shift, the greys in the window alone.
local body=tooltip(R.rows[1].link)
for _,fact in ipairs(R.rows[1].row.facts) do assert((body:find(S.facts.cell(fact).text,1,true)~=nil)==(not fact.neutral),S.facts.cell(fact).text..body) end
function IsShiftKeyDown() return true end
body=tooltip(R.rows[1].link)
for _,fact in ipairs(R.rows[1].row.facts) do assert(fact.neutral or mockTold(body,S.facts.cell(fact).text),body) end
function IsShiftKeyDown() return false end
-- Wearing the piece removes it from the list, and an empty list closes.
local n=#R.rows
worn[10]=720;mockBags[0][1]=mockItem(4768)
mockEvent("PLAYER_EQUIPMENT_CHANGED",10);mockEvent("BAG_UPDATE_DELAYED");settle()
assert(not ids():find("720"),ids());assert(shown()==(#R.rows>0))
R.close();assert(not shown())
-- A level that unlocks nothing stays silent.
levelUp(24);settle();assert(not shown())
-- Gained during a fight, the unit still answering the old level, and twice: one list after the fight.
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED")
levelUp(25,true);levelUp(26,true);for i=1,60 do advance() end
assert(not shown() and R.due.from==24 and R.due.to==26)
mockCombat=false;mockLevel=26;mockEvent("PLAYER_REGEN_ENABLED");settle()
assert(shown() and R.rows[1].id==776 and texts():find("\\nNiveau 26 : 1 nouvelle pièce",1,true),texts())
-- Its two sides are on the line: what it gains, what it costs.
assert(has("+7,2 dégâts/s") and has("+5 Agilité, 2 autres"),texts())
assert(R.rows[1].row.weighed and S.verdict.answer(R.rows[1].row)=="up","a stronger weapon that costs a stat, the day it becomes possible")
-- A fight hides the list and brings it back.
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");assert(not shown())
mockCombat=false;mockEvent("PLAYER_REGEN_ENABLED");settle();assert(shown())
-- Set aside for good, on this character only.
R.ignore(R.rows[1]);assert(not ids():find("776"))
R.close();SlashCmdList.DELTASIM("oublis");settle();assert(not ids():find("776"))
SlashCmdList.DELTASIM("oublis tout");settle()
assert(S.state.reminded==nil)
-- Opening a line shows that piece in the bags.
R.close();levelUp(27);settle()
assert(engineCalls==0)
''')
    saved=display.logout(vm)
    again=session(27,"{[16]=1935,[17]=14151,[5]=2041,[8]=1121,[10]=4768}","{mockItem(720),mockItem(2167)}",saved=saved)
    again.execute('''
login();settle()
local S,R=DeltaSim,DeltaSim.reminders
assert(not shown() and said("/dsim oublis pour la voir")==1)
SlashCmdList.DELTASIM("oublis");settle()
-- A forgotten trade-off is not a reminder: only the gloves are.
assert(shown() and ids()=="720" and has("1 pièce oubliée") and not R.rows[1].new,ids())
R.open(R.rows[1]);mockDrain(60000)
assert(S.essentialModel().page==1 and S.loot.source==1 and S.loot.pick.id==720)
S.frame:Hide()
SlashCmdList.DELTASIM("oublis off");assert(not shown() and DeltaSimDB.reminders==false)
levelUp(28);settle();assert(not shown() and not R.due)
SlashCmdList.DELTASIM("oublis on");worn[10]=720;mockBags[0]={};mockEvent("PLAYER_EQUIPMENT_CHANGED",10);settle()
SlashCmdList.DELTASIM("oublis");settle();assert(not shown() and said("Rien d’oublié")==1)
''')
    print("Level up: login line, new piece, worn, silent level, two levels in a fight, set aside, reload, switch OK")

def quiet():
    # Automatic comparisons off and the window never opened: the character was never read.
    vm=session(22,"{[16]=1935,[5]=2041,[10]=4768}","{mockItem(720)}")
    vm.execute('''
DeltaSimDB={lootAuto=false,displayDefault="essential"}
login();settle()
local S=DeltaSim
assert(not S.live and said("/dsim oublis")==0)
levelUp(23);settle()
assert(S.live.level==23 and shown() and ids()=="720" and engineCalls==0)
''')
    print("Automatic comparisons off: the character is read for the reminder, no login line OK")

def careful():
    vm=session(22,"{[16]=1935,[5]=2041,[10]=1978}","{mockItem(14151),mockItem(5939),mockItem(720),mockItem(4768)}")
    vm.execute('''
canDual=false
login();settle()
local S,R=DeltaSim,DeltaSim.reminders
-- Without Dual Wield a second dagger is not an oversight. White or weaker gloves are not either.
SlashCmdList.DELTASIM("oublis");settle();assert(not shown() and #R.rows==0,ids())
-- Armor alone is worth a word only on an empty slot.
worn[10]=nil;mockEvent("PLAYER_EQUIPMENT_CHANGED",10);settle()
SlashCmdList.DELTASIM("oublis");settle();assert(shown() and ids():find("4768"),ids())
-- The client refuses a piece and nothing worn proves it wrong: no announcement.
R.close();cannot[4768],cannot[5939]=true,true
SlashCmdList.DELTASIM("oublis");settle();assert(#R.rows==0,ids())
-- A dagger is already held: the client's refusal alone does not hide another dagger.
cannot[14151]=true;canDual=true;worn[17]=2092
mockEvent("PLAYER_EQUIPMENT_CHANGED",17);settle()
SlashCmdList.DELTASIM("oublis");settle();assert(ids()=="14151",ids())
assert(engineCalls==0)
''')
    # Mail on a Hunter: the client's yes replaces the warning, its no keeps it.
    vm=session(27,"{[16]=279887,[18]=2505,[5]=252434,[10]=10401}","{mockItem(279829)}",token="HUNTER")
    vm.execute('''
login();settle()
local S,R=DeltaSim,DeltaSim.reminders
assert(verdictOf(279829).rows[1].direction=="gain")
SlashCmdList.DELTASIM("oublis");settle();assert(ids()=="279829" and S.verdict.answer(R.rows[1].row)=="up")
R.close();cannot[279829]=true;S.changed();S.auto.reset();settle()
assert(verdictOf(279829).rows[1].open=="armor" and tooltip(mockItem(279829)):find("Armure à vérifier",1,true))
SlashCmdList.DELTASIM("oublis");settle();assert(#R.rows==0)
''')
    print("Careful: Dual Wield, armor alone, client refusal, learned type, mail confirmed OK")

def bank():
    vm=session(22,"{[16]=1935,[5]=2041,[10]=4768}","{}")
    vm.execute('''
login();settle()
local S,R=DeltaSim,DeltaSim.reminders
mockBags[6]={mockItem(720),mockItem(1978)};mockEvent("BANKFRAME_OPENED");settle()
assert(#S.state.bankSeen==2)
mockEvent("BANKFRAME_CLOSED");settle();assert(#S.loot.bank==0 and #S.state.bankSeen==2)
levelUp(23);settle()
assert(shown() and R.rows[1].id==720 and R.rows[1].where=="bank" and has("Nouveau   Mains, banque 1"),texts())
''')
    picture(vm,"rappel-banque")
    saved=display.logout(vm)
    again=session(23,"{[16]=1935,[5]=2041,[10]=4768}","{mockItem(720)}",saved=saved)
    again.execute('''
login();settle()
local S,R=DeltaSim,DeltaSim.reminders
-- Taken out of the bank since: known once, in the bags.
SlashCmdList.DELTASIM("oublis");settle()
local n=0
for _,list in ipairs({R.rows,R.others}) do for _,e in ipairs(list) do if e.id==720 then n=n+1;assert(e.where=="bag") end end end
assert(n==1,ids())
-- A piece remembered in the bank opens its comparison without the bank.
mockBags[0]={};mockEvent("BAG_UPDATE_DELAYED");settle()
SlashCmdList.DELTASIM("oublis");settle()
R.open(R.rows[1]);mockDrain(60000)
assert(S.loot.source==2 and S.loot.pick.id==R.rows[1].id and S.essentialModel().selected.id==R.rows[1].id)
-- Only links and places are saved.
for _,old in ipairs(S.state.bankSeen) do assert(type(old.link)=="string" and type(old.origin)=="string") end
''')
    print("Bank: remembered when closed, saved, taken out once, detail without the bank OK")

def crowded():
    # Nothing worn and seven pieces in the bags: five lines, then how many are left.
    vm=session(27,"{[16]=1935}","{mockItem(720),mockItem(2041),mockItem(1121),mockItem(1156),mockItem(14151),mockItem(5939),mockItem(776)}")
    vm.execute('''
login();settle()
local S,R=DeltaSim,DeltaSim.reminders
SlashCmdList.DELTASIM("oublis");settle()
assert(shown() and #R.rows==R.limit and #R.others==1 and has(R.counts().." pièces oubliées") and has("+ "..(R.counts()-R.limit).." dans tes sacs. Clique pour comparer, rien n’est équipé pour toi."),texts())
-- None of them is new: no word, no gold border.
assert(not texts():find("Nouveau",1,true))
for _,c in ipairs(S.reminderLayout(R.rows)) do assert(not (c.crop and c.k=="skin3" and c.crop[1]>=DeltaSimNative.well_hot[1] and c.crop[2]<=DeltaSimNative.well_hot[2]),"a forgotten piece is lit as new") end
''')
    picture(vm,"rappel-nombreux")
    vm.execute('''
-- The longest names of the catalogue, from the furthest bank bag.
local R=DeltaSim.reminders
for j,name in ipairs({"Premier Lieutenant Commander's Chevalier Gloves","Thunderfury, Blessed Blade of the Windseeker","Sorlandris, Branch of a Thousand Shapes","Brassards de légionnaire","Rhok'delar, Longbow of the Ancient Keepers"}) do
 R.rows[j].name,R.rows[j].place,R.rows[j].new=name,"Banque 12",j%2==1 or nil
end
texts()
''')
    picture(vm,"rappel-longs")
    print("Crowded list: five lines and the rest counted, longest names OK")

def sixty():
    vm=display.session(level=59)
    vm.execute(SETUP)
    vm.execute('''
mockBags[0]={mockItem(17068),mockItem(8250),mockItem(18821)}
mockEvent("ADDON_LOADED","DeltaSim")
DeltaSimDB.talentString=DeltaSimPresets[3].code;DeltaSimDB.duration=45;DeltaSimDB.durationVariation=0
function GetInventoryItemID(unit,s) return DeltaSimPresets[3].gear[s] end
function GetInventoryItemLink(unit,s) local p=DeltaSimPresets[3];if p.gear[s] then return mockItem(p.gear[s],p.ench[s]) end end
mockEvent("PLAYER_ENTERING_WORLD");settle()
local S,R=DeltaSim,DeltaSim.reminders
-- From level 50 on the pieces already fight as if at level 60. The answer of today stays without a number.
assert(not shown())
for _,item in ipairs(S.loot.bags) do assert(S.verdict.current(item).method=="facts" and not S.verdict.current(item).delta) end
levelUp(60);settle()
-- The simulations run first. Only net gains are announced.
assert(engineCalls>0 and shown() and R.rows[1].id==17068 and R.rows[1].new,ids())
for _,e in ipairs(R.rows) do assert(e.row.delta-e.row.margin>0 and not e.row.partial and has(rounded(e.row.delta).." DPS") and has("à "..rounded(e.row.margin):sub(2).." DPS près"),texts()) end
assert(not ids():find("8250") and has("Niveau 60 : "..#R.rows..(#R.rows>1 and " nouvelles pièces" or " nouvelle pièce")),texts())
''')
    picture(vm,"rappel-60")
    vm.execute('''
local S,R=DeltaSim,DeltaSim.reminders
R.close();SlashCmdList.DELTASIM("auto off");settle()
SlashCmdList.DELTASIM("oublis");assert(said("/dsim auto on")==1 and said("Rien d’oublié")==0)
''')
    # A nearly empty bag: the simulations end before the two seconds of the reminder.
    vm=display.session(level=59)
    vm.execute(SETUP)
    vm.execute('''
worn,enchant=DeltaSimPresets[3].gear,DeltaSimPresets[3].ench
mockBags[0]={mockItem(17068)}
mockEvent("ADDON_LOADED","DeltaSim")
DeltaSimDB.talentString=DeltaSimPresets[3].code;DeltaSimDB.duration=45;DeltaSimDB.durationVariation=0
mockEvent("PLAYER_ENTERING_WORLD");settle()
local S,R=DeltaSim,DeltaSim.reminders
levelUp(60);R.due.wait=1e6
-- The waiting clock keeps ticking by design, so step without waiting for silence.
for i=1,12000 do advance();if S.auto.total==1 and S.auto.done==1 and i>400 then break end end
assert(S.auto.done==1 and not shown())
R.due.wait=0;settle()
local v=S.verdict.current(S.loot.bags[1]);assert(v.direction=="gain",v.status.." "..tostring(v.delta).." "..tostring(v.margin))
assert(shown() and ids()=="17068" and not R.due)
''')
    vm=display.session()
    vm.execute(SETUP)
    vm.execute("worn,enchant=DeltaSimPresets[3].gear,DeltaSimPresets[3].ench")
    vm.execute(display.ROGUE_LOGIN+'''
settle()
assert(not shown() and said("que tu possèdes dépasse")==1)
assert(DeltaSim.state.bankSeen==nil and DeltaSim.state.reminded==nil)
''')
    print("Level 60: after the simulations, net gains only, honest without automatic comparisons OK")

if __name__=="__main__":
    import parallel
    parallel.run("reminders",[(n,()) for n in ("ordering","level_up","quiet","careful","bank","crowded","sixty")])
    print("Reminders OK")
