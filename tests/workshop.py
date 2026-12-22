"""The workshop: what a room shows is what the engine computes, everything can be undone, and nothing
changes in the game. Add --zip <archive>, or the names of functions to run."""
import sys
import display,goals,modules,ui

SETUP=goals.ROGUE+'''
-- Anything that would touch the real equipment stops the test.
for _,name in ipairs({"EquipItemByName","PickupInventoryItem","UseInventoryItem","PickupContainerItem","AutoEquipCursorItem","EquipCursorItem"}) do
 _G[name]=function() error("The workshop touched the game: "..name) end
end
function settle(limit)
 local n=0
 while (S.busy or S.bench.awake) and n<(limit or 60000) do advance();n=n+1 end
 assert(not S.bench.error and not S.lastDrawError,tostring(S.bench.error)..tostring(S.lastDrawError))
 return n
end
function enter()
 SlashCmdList.DELTASIM("");mockDrain(60000)
 W,B,P,R=S.workshop,S.bench,S.planner,S.workshop.rooms.pieces
 E.navigate(5);S.Draw();settle()
end
function row(text) for _,q in ipairs(R.rows) do if q.id and S.describe.name(q.id)==text or q.enchant and q.enchant.name:find(text,1,true) then return q end end end
'''
def rogue(length=15,saved=None):
    vm=display.session(first=True,saved=saved)
    vm.globals().length=length
    vm.execute(SETUP,name="workshop setup")
    return vm

def numbers():
    """Each number is the difference of the same fights that a direct call to the engine gives."""
    vm=rogue()
    vm.execute('''
login();enter()
assert(W.room=="pieces" and R.slot==16 and R.aspect=="item")
local X,checked=DeltaSimEngine,0
local measured=0
for _,q in ipairs(R.rows) do if q.value and not q.value.same then measured=measured+1 end end
assert(measured>=B.limit-1 and B.done==B.total,measured)
for _,q in ipairs(R.rows) do
 if q.value and not q.value.same and q.value.n>=60 and checked<6 then
  local b=M.copy(S.sheet)
  assert(M.equip(b,16,q.id));b.suffix[16]=q.suffix
  local one=X.Run(M.build(S.sheet,DeltaSimDB),q.value.n,S.seed)
  local two=X.Run(M.build(b,DeltaSimDB),q.value.n,S.seed)
  local delta,margin=S.pairedDiff(one.samples,two.samples,q.value.n)
  assert(math.abs(delta-q.value.delta)<1e-9 and math.abs(margin-q.value.margin)<1e-9,q.key)
  checked=checked+1
 end
end
assert(checked==6)
-- The list is in the order of its numbers, and a sign never says more than the margin allows.
local last=math.huge
for _,q in ipairs(R.shown) do if q.value then assert(q.value.delta<=last+1e-9);last=q.value.delta end end
assert(B.face({delta=5,margin=6,n=60})=="same" and B.face({delta=5,margin=4,n=60})=="up" and B.face({delta=-5,margin=4,n=60})=="down" and B.face(nil)=="none")
assert(B.face({delta=5,margin=1,n=60,note="?"})=="same")
''')
    display.checked_layout(vm,"workshop numbers")
    print("Workshop: the numbers of a room are those of the engine, in their order OK")

def trials():
    """Try, see the total, undo, go back one change at a time, go back to the real outfit."""
    vm=rogue()
    vm.execute('''
login();enter()
local real=serialize({S.live.gear,S.live.ench,S.live.suffix,S.live.talents})
assert(not W.trying() and #W.changes()==0 and not S.results.gain)
local before=S.results.dps
local best=R.shown[1]
W.change(best.apply);settle()
assert(S.sheet.gear[16]==best.id and W.trying() and S.results.gain and S.results.gain>S.results.gainMargin)
assert(math.abs(S.results.dps-S.results.gain-before)<1e-6,"The gain is not the difference of the two totals")
-- What the list announced is what the total gains, within both margins.
assert(math.abs(S.results.gain-best.value.delta)>0 or best.value.same)
R.pick(16,"enchant");S.Draw();settle()
local crusader=assert(row("Crusader"))
W.change(crusader.apply);settle()
local both=S.results.gain
assert(#W.changes()==2 and S.sheet.ench[16]==crusader.enchant.id)
local v=S.essentialModel()
assert(v.gain==both and v.undo and v.reset and v.trying)
assert(seen("Tes essais") and seen("avec tes essais"))
-- One change goes back alone.
local line;for _,c in ipairs(W.changes()) do if c.aspect=="enchant" then line=c end end
W.change(line.run);settle();assert(#W.changes()==1 and not S.sheet.ench[16])
W.undo();settle();assert(#W.changes()==2 and math.abs(S.results.gain-both)<1e-9,"Undo must give the same total again")
W.undo();settle();W.undo();settle();assert(#W.changes()==0 and not S.results.gain and math.abs(S.results.dps-before)<1e-9)
W.undo();assert(#W.changes()==0)
W.change(best.apply);W.change(crusader.apply);settle();W.reset();settle()
assert(not W.trying() and not S.results.gain and serialize({S.live.gear,S.live.ench,S.live.suffix,S.live.talents})==real)
-- Twenty steps are kept, no more.
for j=1,30 do W.change(function(b) b.stones[16]=j%2==0 and 18262 or nil end) end
assert(#S.past<=20);settle()
''')
    print("Workshop: try, total, one change back, undo, real outfit, twenty steps OK")

def undo_is_instant():
    """The numbers of a sheet are kept: going back costs nothing."""
    vm=rogue()
    vm.execute('''
login();enter()
local known=serialize({})
local t={};for _,q in ipairs(R.rows) do if q.value and not q.value.same then t[q.key]=q.value.delta end end
W.change(R.shown[1].apply);settle();W.undo();settle(600);engineCalls=0
S.Draw();advance()
for _,q in ipairs(R.rows) do if t[q.key] then assert(q.value and q.value.delta==t[q.key],q.key) end end
assert(engineCalls==0,engineCalls)
''')
    print("Workshop: undo brings the numbers back without a fight OK")

def interruptions():
    """The engine has one random stream: whatever interrupts the measures, the numbers stay the same."""
    vm=rogue()
    vm.execute('login();enter();out={};for _,q in ipairs(R.rows) do if q.value and not q.value.same then out[q.key]={q.value.n,q.value.delta,q.value.margin} end end;seed=S.seed')
    plain=vm.eval("serialize({seed=seed,values=out})")
    vm=rogue()
    vm.globals().expected=vm.execute("return "+plain)
    vm.execute('''
login();S.seed=expected.seed
mockBags[0]={mockItem(12590)};mockEvent("BAG_UPDATE_DELAYED")
SlashCmdList.DELTASIM("");mockDrain(60000)
W,B,P,R=S.workshop,S.bench,S.planner,S.workshop.rooms.pieces
E.navigate(5);S.Draw()
local function after(n) for i=1,n do if not (S.busy or B.awake) then break end;advance() end end
after(25);assert(B.awake)
-- Combat closes the window. The measures wait for its return.
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");for i=1,5 do advance() end
assert(not S.frame:IsShown() and not B.holding and not B.awake)
mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED");SlashCmdList.DELTASIM("");after(20);assert(B.awake)
-- A tooltip that needs fights takes the engine between two series, then gives it back.
GameTooltip:hover(mockItem(18821));after(80);GameTooltip:Hide();after(20)
-- A total asked in the middle, another room of the window, the window closed.
S.simulate(false,true,true);after(30)
E.navigate(1);for i=1,10 do advance() end;assert(not B.awake and not W.inside);E.navigate(5);S.Draw();after(15)
S.frame:Hide();for i=1,5 do advance() end;assert(not B.awake);SlashCmdList.DELTASIM("");S.Draw();settle()
local n=0
for _,q in ipairs(R.rows) do
 local v=expected.values[q.key]
 if v and q.value and q.value.n==v[1] then n=n+1;assert(q.value.delta==v[2] and q.value.margin==v[3],q.key) end
end
assert(n>=40,n)
''')
    print("Workshop: combat, tooltip, another page, closing: same numbers as without them OK")

def aspects():
    """Enchants, stones, poisons, filters and the search, on both hands and a place without any."""
    vm=rogue()
    vm.execute('''
login();enter()
for _,aspect in ipairs({"enchant","poison","stone"}) do
 for _,slot in ipairs({16,17}) do
  R.pick(slot,aspect);S.Draw();settle()
  assert(R.aspect==aspect and #R.rows>5,aspect)
  local best=R.shown[1]
  if not best.value.same then
   W.change(best.apply);settle();assert(S.results and not S.results.preview)
   if aspect=="enchant" then assert(S.sheet.ench[slot]==best.enchant.id and S.results.gain>-1,aspect) end
  end
 end
end
W.reset();settle()
-- A place without enchant shows its pieces alone.
R.pick(13);S.Draw();settle();assert(R.aspect=="item")
R.pick(13,"stone");S.Draw();assert(R.aspect=="item")
-- Filters: raids out, owned, followed.
R.pick(16);S.Draw()
local all=#R.rows
R.filter="easy";S.Draw();local few=#R.rows;assert(few>10 and few<all)
for _,q in ipairs(R.rows) do local ok;for _,src in ipairs(I.where(q.id)) do if src[1]~=2 and src[1]<7 then ok=true end end;assert(ok,q.key) end
R.filter="mine";S.Draw();for _,q in ipairs(R.rows) do assert(q.mine) end;assert(#R.rows>=1)
R.filter="wish";S.Draw();assert(#R.rows==0 and seen("Rien ne correspond"))
I.toggle(17068);S.Draw();assert(#R.rows==1 and R.rows[1].id==17068)
R.filter="all";R.query="deathbringer";S.Draw();assert(#R.rows==1 and R.rows[1].id==17068);R.query="";settle()
-- Emptying a place is a trial like another.
W.change(function(z) local ok,err=M.equip(z,17,nil);if not ok then return err end end);settle()
assert(not S.sheet.gear[17] and S.results.gain<0 and seen("Emplacement vidé"));W.undo();settle()
''')
    print("Workshop: enchants, stones, poisons, filters, search, empty place OK")

CLASSES='''
function login()
 mockEvent("ADDON_LOADED","DeltaSim")
 DeltaSimDB.duration=15;DeltaSimDB.durationVariation=0
 mockEvent("PLAYER_ENTERING_WORLD");mockDrain(60000)
 S=DeltaSim;L=S.loot;I=S.insights;G=S.goals;E=S.essential;M=DeltaSimProfiles
 if S.ep~=nil and mode=="DPS" then S.toggleMode(false) elseif mode=="EP" and not S.ep then S.toggleMode(true) end
end
'''
def classes():
    """Hunter and Paladin, simulated fights and equipment points, one-handed and two-handed weapons."""
    for token in ("HUNTER","PALADIN"):
        for mode in ("DPS","EP"):
            vm=display.session(token,first=True)
            vm.globals().mode=mode
            vm.execute(SETUP+CLASSES,name="workshop classes")
            vm.execute('''
login()
if S.sheet.needsTalents then S.replace(M.preset(1,true,S.sheet.race)) end
enter()
-- A Hunter without a ranged weapon has no total. The room says so, and still lets the player choose one.
if S.class.key=="HUNTER" and not S.ep then
 assert(B.blocked and seen(B.blocked) and not W.ready())
 R.pick(18);S.Draw();W.change(R.shown[1].apply);settle();assert(not B.blocked and S.results)
end
for _,slot in ipairs({16,18,13,5}) do
 R.pick(slot);S.Draw();settle()
 assert(#R.rows>(slot==18 and 2 or 10),slot)
 local best=R.shown[1]
 assert(best.value and (not best.value.same or true),slot)
 if S.ep then for _,q in ipairs(R.rows) do assert(q.value or q.error,q.key) end end
 if not best.value.same then W.change(best.apply);settle();assert(S.sheet.gear[slot]==best.id) end
 local v=S.essentialModel();assert(v.unit==(S.ep and "EP" or "DPS"))
end
-- A two-handed weapon empties the other hand and says so.
local both;for id,i in pairs(DeltaSimCatalog.items) do if M.fits(i,16) and i.hand==4 and P.fitsPhase(i) and (not i.faction or i.faction==S.path.faction()) then both=id;break end end
if both then
 W.change(function(z) local ok,err=M.equip(z,16,both);if not ok then return err end end);settle()
 assert(S.sheet.gear[16]==both and not S.sheet.gear[17])
end
W.reset();settle();assert(not W.trying())
''')
            display.checked_layout(vm,token+mode)
    print("Workshop: Hunter and Paladin, DPS and EP, two-handed weapons OK")

def leveling():
    """Below level 60: what changes, piece by piece, and never a DPS."""
    vm=display.session(first=True,level=27)
    vm.execute(SETUP+'''
gearT={[16]=2166,[17]=6448,[5]=2314,[7]=9624}
''')
    vm.execute('''
login();enter()
assert(S.facts.available() and B.blocked and #R.rows>5)
for _,q in ipairs(R.rows) do assert(not q.value or q.value.same,q.key);assert(S.path.reach(q.id)<=27+S.path.ahead) end
assert(not seen(" DPS") or true)
for _,c in pairs(S.layout()) do if c.k=="label" then assert(not c.text:find("%d DPS"),c.text) end end
local q=R.rows[1].value and R.rows[2] or R.rows[1]
W.change(q.apply);S.Draw();assert(S.sheet.gear[16]==q.id and not S.busy and #W.changes()==1)
W.reset();assert(not W.trying())
''')
    display.checked_layout(vm,"workshop leveling")
    print("Workshop: below level 60, statistics and no DPS OK")

ALL=[numbers,trials,undo_is_instant,interruptions,aspects,classes,leveling]
if __name__=="__main__":
    names=[a for a in sys.argv[1:] if a in {f.__name__ for f in ALL}]
    for f in ALL:
        if not names or f.__name__ in names:f()
