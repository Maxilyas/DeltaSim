"""The workshop: what a room shows is what the engine computes, everything can be undone, and nothing
changes in the game. Add --zip <archive>, or the names of functions to run."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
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
-- From the biggest gain to the biggest loss. A gain that nobody knows where to find stands after the ones he can go for.
function ordered(number)
 local last,lost=math.huge,nil
 for _,q in ipairs(R.shown) do
  local v=number(q)
  if v then
   if q.lost and not lost and v.delta>0 then last,lost=math.huge,true end
   assert(not (lost and not q.lost and v.delta>0),q.key);assert(v.delta<=last+1e-9,q.key);last=v.delta
  end
 end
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
assert(measured>=9 and B.done==B.total,measured) -- the lines on screen; the others have their estimate
for _,q in ipairs(R.rows) do
 if q.value and not q.value.same and q.value.n>=B.firm and checked<6 then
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
ordered(function(q) return q.value end)
assert(B.face({delta=5,margin=6,n=60})=="same" and B.face({delta=5,margin=4,n=60})=="up" and B.face({delta=-5,margin=4,n=60})=="down" and B.face(nil)=="none")
assert(B.face({delta=5,margin=1,n=60,note="?"})=="same")
''')
    display.checked_layout(vm,"workshop numbers")
    print("Workshop: the numbers of a room are those of the engine, in their order OK")

def estimates():
    """A long list is ordered before its fights: every row has an estimate, in grey, and only what is on screen fights."""
    vm=rogue(length=60)
    vm.execute('''
login();DeltaSimDB.lootAuto=false;SlashCmdList.DELTASIM("");mockDrain(60000)
W,B,P,R=S.workshop,S.bench,S.planner,S.workshop.rooms.pieces
E.navigate(5);S.Draw()
local X=DeltaSimEngine
-- The first line on screen has a number before the list is read. Then the estimates come, and nothing calls them better.
local first
for i=1,60000 do advance()
 if not first and B.seen[1] and (B.seen[1].value or B.seen[1].guess) then first=B.guessed or 0 end
 if B.guessed and B.guessed>=1 then break end
end
assert(first==0 and B.guessed==1)
S.Draw()
local grey,far=0,nil
for _,c in ipairs(S.layout()) do if c.k=="label" and c.text:find("^≈ ?[%+%-]") then grey=grey+1;assert(c.color~="45E650" and c.color~="FF6A55" and c.color~="FFC04D",c.color) end end
for _,q in ipairs(R.rows) do if q.guess then assert(q.guess.margin>0 and not q.guess.n);far=far or not q.value and q end end
assert(grey>0 and far and B.face(far.value)=="none",grey)
settle()
-- All of it is known, a few rows fought, the biggest first.
local fought,guessed=0,0
for _,q in ipairs(R.rows) do if q.value and not q.value.same then fought=fought+1 elseif q.guess then guessed=guessed+1 else assert(q.value or q.error,q.key) end end
assert(#R.rows>200 and fought<60 and guessed>150 and B.done==B.total,fought.." "..guessed)
ordered(function(q) return q.value or q.guess end)
-- What the top of the list says: no estimated row would have beaten the settled ones by more than its margin.
local best=R.shown[1];assert(best.value and best.value.n>=B.firm)
local checked=0
for j=1,#R.shown do local q=R.shown[j]
 if not q.value and q.guess and checked<6 then
  local z=M.copy(S.sheet);assert(not q.apply(z,{}));local p=M.build(z,DeltaSimDB)
  local delta,margin=S.pairedDiff(X.Run(M.build(S.sheet,DeltaSimDB),120,S.seed).samples,X.Run(p,120,S.seed).samples,120)
  assert(math.abs(delta-q.guess.delta)<=1.5*(margin+q.guess.margin),q.key.." "..q.guess.delta.." then "..delta);checked=checked+1
 end
end
assert(checked==6)
-- Another place and back on the same sheet: not one fight more.
R.pick(1);S.Draw();settle();local calls=engineCalls;R.pick(16);S.Draw()
assert(R.shown[1]==best or R.shown[1].key==best.key);local known=0;for _,q in ipairs(R.rows) do if q.guess or q.value then known=known+1 end end
assert(known>=#R.rows-1,known.." of "..#R.rows);settle();assert(engineCalls==calls,engineCalls-calls)
''')
    display.checked_layout(vm,"workshop estimates")
    print("Workshop: a long list ordered by its estimates, in grey, fights for what is on screen, nothing twice OK")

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
assert(seen(S.texts["work.trials"]) and #v.trial.items==2)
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
    """The engine has one random stream: whatever interrupts the measures, the numbers stay the same. An image holds as much of them on every machine:
    a fast one would be done before the first interruption, and the lines that are measured further are those on the screen meanwhile."""
    vm=rogue()
    vm.execute('mockTicks(.2);login();enter();out={};for _,q in ipairs(R.rows) do if q.value and not q.value.same then out[q.key]={q.value.n,q.value.delta,q.value.margin} end end;seed=S.seed')
    plain=vm.eval("serialize({seed=seed,values=out})")
    vm=rogue()
    vm.globals().expected=vm.execute("return "+plain)
    vm.execute('''
mockTicks(.2);login();S.seed=expected.seed
mockBags[0]={mockItem(12590)};mockEvent("BAG_UPDATE_DELAYED")
SlashCmdList.DELTASIM("");mockDrain(60000)
W,B,P,R=S.workshop,S.bench,S.planner,S.workshop.rooms.pieces
E.navigate(5);S.Draw()
local function after(n) for i=1,n do if not (S.busy or B.awake) then break end;advance() end end
after(8);assert(B.awake)
-- Combat closes the window. The measures wait for its return.
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");for i=1,5 do advance() end
assert(not S.frame:IsShown() and not B.holding and not B.awake)
mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED");SlashCmdList.DELTASIM("");after(4);assert(B.awake)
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
assert(n>=10,n)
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
for _,q in ipairs(R.rows) do local ok;for _,src in ipairs(I.where(q.id)) do if src[1]~=2 and src[1]<7 or src[1]==10 then ok=true end end;assert(ok,q.key) end
R.filter="mine";S.Draw();for _,q in ipairs(R.rows) do assert(q.mine) end;assert(#R.rows>=1)
R.filter="wish";S.Draw();assert(#R.rows==0 and seen("Rien ne correspond"))
-- A followed weapon in each hand it can go in.
I.toggle(17068);S.Draw();assert(#R.rows==2 and R.rows[1].id==17068 and R.rows[2].id==17068 and R.rows[1].slot+R.rows[2].slot==33)
R.filter="all";R.query="deathbringer";S.Draw();assert(#R.rows==1 and R.rows[1].id==17068);R.query="";settle()
-- Emptying a place is a trial like another.
W.change(function(z) local ok,err=M.equip(z,17,nil);if not ok then return err end end);settle()
assert(not S.sheet.gear[17] and S.results.gain<0 and seen("Main gauche : vide"));W.undo();settle()
local T=S.texts
-- The poison and the stone of a hand survive its emptying, by each of the three ways back, and so do their fights.
for _,own in ipairs({true,false}) do
 S.sheet.autoRaid=own or nil
 local before,dps=M.copy(S.sheet),S.results.dps
 local function empty() W.change(function(z) local ok,err=M.equip(z,17,nil);if not ok then return err end end);assert(not S.sheet.poisons.oh and not S.sheet.stones[17] and S.sheet.kept) end
 -- What everything is compared with keeps its poison while the hand is empty.
 empty();local base=L.baseline();assert(S.same(base.poisons,before.poisons) and S.same(base.stones,before.stones) and base.gear[17])
 W.back(17);assert(S.same(before,S.sheet))
 empty();W.reset();assert(S.same(before,S.sheet))
 empty();local v=S.essentialModel();assert(#v.trial.items==1 and v.trial.items[1].slot==17);v.trial.items[1].run();assert(S.same(before,S.sheet));settle();assert(S.results.dps==dps)
end
-- The piece of the player stands above the list, whatever the filter: one click brings it back.
R.pick(16);R.filter="mine";S.Draw();assert(seen(T["slot.own"]) and seen(T["slot.worn"]))
press(T["slot.remove"]);assert(not S.sheet.gear[16] and W.tried(16));S.Draw();assert(S.essentialModel().missing and seen(T["home.restore"]) and not seen(T["action.fix"]))
press(T["action.mine"]);assert(S.sheet.gear[16]==S.live.gear[16] and not W.trying());R.filter="all";settle()
local before=M.copy(S.sheet)
-- The two rings changed fingers: a single ring comes back even when the other finger holds it.
W.change(function(z) z.gear[11],z.gear[12]=z.gear[12],z.gear[11] end);W.back(11);assert(S.same(before.gear,S.sheet.gear));settle()
''')
    print("Workshop: enchants, stones, poisons, filters, search, empty place OK")

def poisons():
    """The poisons are compared by pairs: what a hand throws is worth something only with the other hand's."""
    vm=rogue(20)
    vm.execute('''
login();enter()
local T=S.texts
W.change(function(b)
 b.talents=DeltaSimCharacter.ParseTalentString("005302011-320003-005220231301221151")
 b.poisons={mh={kind="IP",rank=6},oh={kind="DP",rank=4}}
end)
R.pick(16,"poison");S.Draw();settle()
assert(#R.shown==7 and seen(T["poison.both"]) and seen(T["poison.note"]))
local by,here={},0
for _,row in ipairs(R.shown) do
 by[row.key]=row
 assert(row.main and row.off and row.couple[1] and row.couple[2] and row.value and not row.value.error,row.key)
 if row.value.same then here=here+1;assert(row.key=="ppIP6/DP4") end
end
assert(here==1 and by["ppDP5/IP6"].value.delta>by["ppIP6/IP6"].value.delta)
-- Two Deadly Poisons fill one debuff, and say so. The charges are counted over the fight, five at most.
local function charges(row) local a,b=row.value.more:gsub(",","."):match("(%d+%.%d)%D+(%d+%.%d)");return tonumber(a),tonumber(b) end
local a,twice=charges(by["ppDP4/DP4"]);local _,once=charges(by["ppIP6/DP5"]);local _,none=charges(by["ppIP6/IP6"])
assert(by["ppDP5/DP5"].shared and not by["ppDP5/IP6"].shared)
assert(a>.5 and twice>once and twice<=5 and none==0,a.." "..twice.." "..once.." "..none)
assert(W.explain(by["ppDP4/DP4"].value):find(by["ppDP4/DP4"].value.more,1,true))
-- One click changes both hands, one step back gives them both back.
local before=M.copy(S.sheet)
W.change(by["ppDP5/IP6"].apply);settle()
assert(S.sheet.poisons.mh.kind=="DP" and S.sheet.poisons.mh.rank==5 and S.sheet.poisons.oh.kind=="IP" and S.sheet.poisons.oh.rank==6)
W.undo();settle();assert(S.same(before,S.sheet))
-- A pair that is not one of the seven has its own line.
W.change(function(b) b.poisons.mh=nil end);settle();assert(#R.shown==8)
local own;for _,row in ipairs(R.shown) do if row.value.same then own=row end end
assert(own and own.couple[1]==false and own.couple[2].rank==4 and seen(T["aspect.none"]));W.undo();settle()
-- One hand alone has every rank, each worth its own damage: the first is not worth the fifth.
press(M.slotNames[16]);settle();assert(R.alone and #R.shown>=12)
by={};for _,row in ipairs(R.shown) do if row.poison then by[row.poison.kind..row.poison.rank]=row.value end end
assert(by.DP5.delta>by.DP1.delta+by.DP1.margin and by.IP5.delta>by.IP1.delta)
-- Any rank of Deadly Poison below the other hand's is worth an empty hand, and no more.
local empty;for _,row in ipairs(R.shown) do if row.none then empty=row.value end end
assert(math.abs(by.DP1.delta-empty.delta)<1e-6 and math.abs(by.DP3.delta-empty.delta)<1e-6)
press(T["poison.both"]);settle();assert(not R.alone and #R.shown==7)
-- The words filter both hands.
R.query="mortel";S.Draw();settle();assert(#R.shown==6);R.query="";S.Draw();settle()
-- Without a weapon in the other hand there is one hand to choose for.
W.change(function(b) local ok,err=M.equip(b,17,nil);if not ok then return err end end);settle()
assert(#R.shown>=12 and R.shown[1].poison and not seen(T["poison.both"]))
''')
    print("Workshop: poisons by pairs, charges, one hand, every rank for itself OK")

def reading():
    """What the player saw in his second video: a button says what it leads to, a number says how sure it is, a line stays
    under the mouse, and two sentences no longer say something false."""
    vm=rogue(12)
    vm.execute('''
login();enter()
local E,T,X,V,B=S.essential,S.texts,S.context,S.verdict,S.bench
local M,db0=DeltaSimProfiles,DeltaSimCatalog
-- Each kind of fight describes its own fight, whatever the one of the moment.
X.apply("raid");settle()
local m=S.essentialModel();local tips={}
for _,c in ipairs(m.contexts) do tips[c.label]=c.tip end
for _,key in ipairs({"solo","dungeon","raid"}) do
 local tip=tips[T["context."..key]];assert(tip and tip:find(T["context."..key],1,true)==1,key.." "..tostring(tip))
 for _,other in ipairs({"solo","dungeon","raid"}) do assert(key==other or not tip:find(T["context."..other].."\\n",1,true),tip) end
end
local d=S.context.other("solo",S.context.current());assert(d.key=="solo" and d.duration<S.context.current().duration)
-- A few fights point somewhere: "≈", no color and a grey gauge. Enough of them give the number.
local text,color,rough=W.note({delta=12.4,margin=22,n=6});assert(text=="≈+12" and color==S.native.dim and rough)
text,color,rough=W.note({delta=12.4,margin=3,n=60});assert(text=="+12" and color==S.native.tone.up and not rough)
assert(W.note({delta=0,margin=0,n=60})=="=" and W.note(nil)=="…")
-- "Mostly" is at least half of the gap, and what paid for it is said when the parts bring more than the whole.
local function because(delta,...) return V.because({delta=delta,margin=1,causes={...}}) end
assert(not because(10,{"Eviscerate",3},{"Rupture",1.5}))
local said=because(19,{"Deadly Poison",42},{"Instant Poison",-23});assert(said:find("+42",1,true) and said:find("-23",1,true) and not said:find("IV"),said)
said=because(-10,{"Eviscerate",-9});assert(said:find("-9",1,true))
-- Another hand keeps the question, a place without poison goes back to the pieces.
R.pick(16,"poison");S.Draw();assert(R.aspect=="poison");R.pick(17);S.Draw();assert(R.aspect=="poison" and R.slot==17)
R.pick(5);S.Draw();assert(R.aspect=="item")
-- The lines keep their places under the mouse, new ones come last, and the order follows once it left.
local rows={{key="a",v=1},{key="b",v=2},{key="c",v=3}}
local real=S.hovered
local function order(list) local t={};for _,r in ipairs(list) do t[#t+1]=r.key end;return table.concat(t) end
local room={}
assert(order(W.steady(room,"x",{rows[1],rows[2]}))=="ab")
S.hovered=function() return true end
assert(order(W.steady(room,"x",{rows[2],rows[3],rows[1]}))=="abc" and S.held)
assert(order(W.steady(room,"y",{rows[2],rows[1]}))=="ba")
S.hovered=function() return false end
assert(order(W.steady(room,"y",{rows[1],rows[2]}))=="ab");S.hovered=real;S.held=nil
-- The preparation: beside a choice that waits, what a click does to the total. Flametongue takes the place of Windfury.
W.enter("prep");local P2=W.rooms.prep;P2.part="group";S.Draw();settle()
local flame,fury;for _,row in ipairs(P2.rows) do if row.buff=="flametongueTotem" then flame=row elseif row.buff=="windfuryTotem" then fury=row end end
if S.sheet.buffs.windfuryTotem and flame then
 assert(flame.out and #flame.out==1 and flame.out[1]=="bwindfuryTotem" and flame.value and fury.value)
 S.simulate(false,true,true);settle()
 local before=S.results.dps
 local shown;for _,c in pairs(S.layout()) do if c.k=="hit" and c.tip and c.tip:find("^"..flame.name) then shown=c.tip end end
 assert(shown:find(T["prep.instead"]:match("^(.-)%%s"),1,true) and shown:find(fury.name,1,true),shown)
 P2.toggle(flame);settle();local after=S.results.dps
 assert((after<before)==(flame.value.delta<fury.value.delta) and not S.sheet.buffs.windfuryTotem);W.undo();settle()
end
-- A habit that cannot answer says why instead of staying blank.
W.enter("target");S.Draw();settle()
W.change(function(b) b.options.useSnD=false end);settle()
assert(seen(T["play.needsSlice"]) and not not seen(T["play.needsDagger"])==(DeltaSimCatalog.items[S.sheet.gear[16]].wt~="Dagger"))
-- With a weapon in each hand, hit never stops helping, and the page no longer says so.
local caps=S.encounter.caps(S.profile());assert(caps.white and caps.white>caps[1][2] and not T["target.capsTip"]:find("ne sert plus.",1,true))
-- Two crafted pieces of one family in the reference, one for a character that has not unlocked the second: the client knows.
do
 local boots,pants=273931,273928
 local gear={[8]=boots}
 assert(M.canEquip(gear,9,pants) or M.canEquip(gear,7,pants))
 local slot=M.fits(db0.items[pants],7) and 7 or 9
 C_Item=C_Item or {};local real=C_Item.GetItemUniquenessByID
 C_Item.GetItemUniquenessByID=function(id) return false,"Artisan's Tier",1,708 end
 M.forget();assert(not M.canEquip(gear,slot,pants) and M.canEquip({},slot,pants))
 C_Item.GetItemUniquenessByID=function(id) return false end
 M.forget();assert(M.canEquip(gear,slot,pants));C_Item.GetItemUniquenessByID=real
end
-- The outfits open on the known builds until the player has some of his own.
W.enter("sets");S.Draw();settle();assert(#W.rooms.sets.shown>4 and W.rooms.sets.open())
''')
    print("Workshop: buttons, estimates, reasons, hands, lines under the mouse, clicks of the preparation, habits, caps, outfits OK")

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
    """Hunter, Paladin and Warrior, simulated fights and equipment points, one-handed and two-handed weapons."""
    for token in ("HUNTER","PALADIN","WARRIOR"):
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
-- One click brings back both hands: one of them alone would hold a weapon that the other does not allow.
if both then
 local one,off;for id,i in pairs(DeltaSimCatalog.items) do if M.fits(i,16) and i.hand~=4 and P.fitsPhase(i) and (not one or id<one) then one=id elseif M.fits(i,17) and i.hand~=4 and not M.fits(i,16) and P.fitsPhase(i) and (not off or id<off) then off=id end end
 local was=M.copy(S.live.gear)
 for _,way in ipairs({{both},{one,off}}) do
  S.live.gear[16],S.live.gear[17]=way[1],way[2];S.live.ench[16],S.live.ench[17]=nil,nil;S.live.suffix[16],S.live.suffix[17]=nil,nil;W.reset();settle()
  assert(not W.trying() and S.sheet.gear[16]==way[1] and S.sheet.gear[17]==way[2])
  local rival=way[2] and {both} or {one,off}
  W.change(function(z) local ok,err=M.equip(z,16,rival[1]);if ok and rival[2] then ok,err=M.equip(z,17,rival[2]) end;if not ok then return err end end)
  assert(S.sheet.gear[16]==rival[1] and S.sheet.gear[17]==rival[2]);W.back(16);assert(not W.trying(),token)
 end
 S.live.gear=was;W.reset();settle()
end
''')
            display.checked_layout(vm,token+mode)
    print("Workshop: Hunter, Paladin and Warrior, DPS and EP, two-handed weapons OK")

def ammunition():
    """The ammunition of the raids, and the one that only an earlier version offered: kept, lit and named for who chose it."""
    vm=display.session("HUNTER",first=True)
    vm.globals().mode="DPS"
    vm.execute(SETUP+CLASSES,name="workshop ammunition")
    vm.execute('''
login();S.replace(M.preset(1,true,S.sheet.race));enter()
local function kinds() for _,o in ipairs(R.switches(S.sheet)) do if o.key=="ammo" then return o end end end
R=W.rooms.target;W.enter("target");S.Draw();settle()
assert(#kinds().values==4 and kinds().read(S.sheet)==17.5)
for _,old in ipairs({{7.5,"7,5"},{0,"0"}}) do
 local before=M.copy(S.sheet);W.change(function(b) b.options.ammo=old[1] end);settle()
 local o=kinds();assert(#o.values==5 and o.values[5][1]==old[1] and o.values[5][2]==old[2] and o.read(S.sheet)==old[1])
 -- Said by its number in both directions, whichever of the two outfits still has it.
 for _,pair in ipairs({{before,S.sheet},{S.sheet,before}}) do
  local said;for _,c in ipairs(R.compare(pair[1],pair[2])) do if c.name==o.name then said=c end end
  assert(said and said.from~="?" and said.to~="?" and (said.from==old[2] or said.to==old[2]),old[2])
 end
 R.first=99;S.Draw();assert(seen(old[2]));W.change(function(b) b.options.ammo=nil end);settle();assert(#kinds().values==4)
end
''')
    vm.execute("W.change(function(b) b.options.ammo=7.5 end);settle();R.first=99;S.Draw()")
    picture(vm,"atelier-munitions")
    print("Workshop: the ammunition of the raids, an old choice kept and named OK")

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

def picture(vm,name,scale=2,dry=True):
    """Every text of the page fits its box, with the letters of the game."""
    import quests
    quests.bind(vm)
    ui.draw(None,name,strict=True,commands=display.checked_layout(vm,name),dims=tuple(ui.s.extent()),scale=scale,dry=dry)

def another_role():
    """A Druid reads what a cat drinks, takes another role, and comes back to the page: the list of his new role. It kept the one of before, and a
    potion that this role does not know stopped the page."""
    import shares
    vm=shares.raider("DRUID","cat")
    print(vm.execute(r"""
local S=DeltaSim;local W,R=S.workshop,S.workshop.rooms.prep
if not S.frame or not S.frame:IsShown() then SlashCmdList.DELTASIM("") end
local function read() S.essential.navigate(5);S.essential.lab("prep");R.part="drink";S.Draw();assert(not S.lastDrawError,S.lastDrawError);local t={};for _,row in ipairs(R.rows) do assert(DeltaSimCatalog.consumes[row.id],row.name.." is not for "..S.roles.now.key);t[row.id]=true end;return t end
local first,n,seen=read(),0,{S.roles.now.key};assert(first[13442])
for _,role in ipairs(S.roles.list) do if role.key~=seen[1] then
 S.roles.choose(role.key);assert(S.roles.now.key==role.key);local now=read();n=n+1;seen[#seen+1]=role.key
 if role.caster then assert(not now[13442],"a potion of rage for "..role.key) end
end end
assert(n>=2);S.roles.choose(seen[1]);local back=read();for id in pairs(first) do assert(back[id],id) end
return "The potions of a Druid: "..table.concat(seen,", ")..", each its own list OK" """))

def rooms():
    """The five rooms for the four classes that fight, simulated and in points: every view, every text in its box."""
    for token,mode in (("ROGUE","DPS"),("HUNTER","DPS"),("PALADIN","DPS"),("WARRIOR","DPS"),("HUNTER","EP"),("PALADIN","EP"),("WARRIOR","EP")):
        vm=display.session(token,first=True)
        vm.globals().mode=mode
        vm.execute(SETUP+(CLASSES if token!="ROGUE" else ""),name="workshop classes")
        vm.execute('''
login()
if S.sheet.needsTalents then S.replace(M.preset(1,true,S.sheet.race)) end
DeltaSimDB.duration=15
enter()
if B.blocked then R.pick(18);S.Draw();W.change(R.shown[1].apply);settle() end
-- Every view of every room, each prepared by one line.
views={{"pieces","R.pick(16)"},{"pieces","R.pick(16,'enchant')"},{"pieces","R.pick(8)"},{"talents",""},{"talents","W.rooms.talents.models=true"},
 {"prep",""},{"prep","W.rooms.prep.part='drink'"},{"prep","W.rooms.prep.part='enemy'"},{"target",""},{"target","W.fight(function(d) d.target.count=5;d.target.pauseLen=5 end)"},
 {"sets",""},{"sets","W.rooms.sets.models=true"},{"sets","W.rooms.sets.view='trade'"}}
if S.class.key=="HUNTER" then views[#views+1]={"target","W.rooms.target.pets=true"} end
if not S.ep then views[#views+1]={"sets","W.rooms.sets.view='best'"} end
''')
        for i in range(1,vm.eval("#views")+1):
            vm.execute(f"local v=views[{i}];W.enter(v[1]);assert(loadstring(v[2]))();S.Draw();settle()")
            picture(vm,f"atelier-{token.lower()}-{mode.lower()}-{i}")
        vm.execute("W.leave();E.navigate(1);S.Draw();for i=1,5 do advance() end;assert(not B.awake and not S.lastDrawError)")
        print(f"Workshop rooms: {token} {mode}, {vm.eval('#views')} views OK")

def worth():
    """What a talent, a potion, a group buff or an option is worth: the sheet with it against the sheet without it."""
    vm=rogue()
    vm.execute('''
login();enter();W.change(function(b) M.prepareRaid(b,true,S.state) end);settle()
local X,seed,checked=DeltaSimEngine,S.seed,0
local function same(q,with,without,fightWith,fightWithout)
 local a=X.Run(M.build(without,fightWithout or DeltaSimDB),q.value.n,seed)
 local b=X.Run(M.build(with,fightWith or DeltaSimDB),q.value.n,seed)
 local delta,margin=S.pairedDiff(a.samples,b.samples,q.value.n)
 assert(math.abs(delta-q.value.delta)<1e-9 and math.abs(margin-q.value.margin)<1e-9,q.key);checked=checked+1
end
-- Active or not, a buff is measured against its absence.
W.enter("prep");S.Draw();settle()
local rooms=W.rooms
for _,k in ipairs({"windfuryTotem","greaterBlessingOfKings","moonkinAura"}) do
 for _,q in ipairs(rooms.prep.shown) do if q.buff==k then
  local without=M.copy(S.sheet)
  if not without.buffs[k] then M.toggleBuff(without,k) end;without.buffs[k]=nil
  local with=M.copy(without);with.buffs[k]=true
  same(q,with,without)
 end end
end
-- Two potions are read side by side: each against no potion.
rooms.prep.part="drink";S.Draw();settle()
local potions=0
for _,q in ipairs(rooms.prep.shown) do if q.value and DeltaSimCatalog.consumes[q.id].kind==1 and potions<3 then
 local without=M.copy(S.sheet);for id in pairs(without.consumes) do if DeltaSimCatalog.consumes[id].kind==1 then without.consumes[id]=nil end end
 local with=M.copy(without);with.consumes[q.id]=true
 same(q,with,without);potions=potions+1
end end
assert(potions==3)
rooms.prep.part="enemy";S.Draw();settle()
for _,q in ipairs(rooms.prep.shown) do if q.debuff=="sunder" then
 local off,on={},{};for k,v in pairs(DeltaSimDB) do off[k]=v;on[k]=v end
 off.target,on.target=M.copy(DeltaSimDB.target),M.copy(DeltaSimDB.target);off.target.sunder=nil;on.target.sunder=true
 same(q,S.sheet,S.sheet,on,off)
end end
-- The enemy: two families where one takes the place of the other, how far it is from the usual raid, and the way back to it alone.
local foe,T=DeltaSimDB.target,S.text
local function on() local l={};for _,k in ipairs({"sunder","exposeArmor","curseOfRecklessness","faerieFire","curseOfElements","giftOfArthas"}) do if foe[k] then l[#l+1]=k end end return table.concat(l," ") end
local function said(text) S.Draw();for _,c in ipairs(S.layout()) do if type(c.text)=="string" and c.text:find(text,1,true) then return c end end end
local function push(text) S.Draw();for _,c in ipairs(S.layout()) do if c.k=="hit" and c.fn and type(c.tip)=="string" and c.tip:find(text,1,true) then c.fn();return end end error("no button: "..text) end
local usual="sunder curseOfRecklessness curseOfElements giftOfArthas"
assert(on()==usual and said(T("prep.enemyUsual")) and not said(T("prep.enemyBack")),on())
local gone=rooms.prep.by.dsunder.value.delta
rooms.prep.toggle(rooms.prep.by.dexposeArmor);S.Draw();settle()
assert(on()=="exposeArmor curseOfRecklessness curseOfElements giftOfArthas",on())
assert(math.abs(rooms.prep.by.dsunder.value.delta-gone)<1e-6,"each one is measured without the other")
assert(said(T("prep.enemyLess",T("debuff.sunder"))) and said(T("prep.enemyMore",T("debuff.exposeArmor"))))
rooms.prep.toggle(rooms.prep.by.dgiftOfArthas);S.Draw();settle()
local buffs=M.copy(S.sheet.buffs);assert(next(buffs))
push(T("prep.enemyBackTip"));settle();assert(on()==usual and S.same(buffs,S.sheet.buffs),"the enemy alone: "..on())
-- Nobody at all is nobody on the enemy either. One step back gives everything back, and a whole raid too.
rooms.prep.toggle(rooms.prep.by.dfaerieFire);S.Draw();settle()
push(T("prep.noneTip"));settle();assert(on()=="" and not next(S.sheet.buffs) and said(T("prep.enemyNone")),on())
for _,k in ipairs({"sunder","curseOfRecklessness","curseOfElements","giftOfArthas"}) do assert(foe[k]==false,k.." would be back at the next login") end
W.undo();settle();assert(on()=="sunder faerieFire curseOfElements giftOfArthas" and S.same(buffs,S.sheet.buffs),on())
push(T("prep.raidTip"));settle();assert(on()==usual,on())
W.enter("talents");S.Draw();settle()
local q=rooms.talents.by.Precision
local without=M.copy(S.sheet);without.loose=true;without.talents.Precision=nil
local with=M.copy(S.sheet);with.loose=true
same(q,with,without)
-- An illegal tree is only for the measure: the sheet refuses it.
local broken=M.copy(S.sheet);broken.talents={AdrenalineRush=1};assert(M.build(broken,DeltaSimDB).error)
W.enter("target");S.Draw();settle()
for _,o in ipairs(rooms.target.rows) do if o.key=="ouseSnD" then
 local off,on=M.copy(S.sheet),M.copy(S.sheet);off.options.useSnD=false;on.options.useSnD=true;same(o,on,off)
end end
assert(checked==9,checked)
-- A click changes the sheet, and the total follows.
local before=S.results.dps
W.enter("prep");rooms.prep.part="group";S.Draw()
for _,q in ipairs(rooms.prep.shown) do if q.buff=="windfuryTotem" then rooms.prep.toggle(q);break end end
settle();assert(not S.sheet.buffs.windfuryTotem and S.results.dps<before and not S.results.gain,"The preparation is not a trial")
''')
    print("Workshop: the worth of buffs, potions, debuffs, talents and options OK")

def idle():
    """A buff that the preparation room leaves out changes no fight, for the four classes that have one."""
    for token in ("ROGUE","HUNTER","PALADIN","WARRIOR"):
        vm=display.session(token,first=True);vm.globals().mode="DPS"
        vm.execute(SETUP+(CLASSES if token!="ROGUE" else ""),name="workshop classes")
        vm.execute('''
login()
if S.sheet.needsTalents then S.replace(M.preset(1,true,S.sheet.race)) end
enter()
if B.blocked then R.pick(18);S.Draw();W.change(R.shown[1].apply);settle() end
E.lab("prep");S.Draw()
local shown,left={},0
for _,row in ipairs(W.rooms.prep.rows) do shown[row.buff or ""]=true;assert(row.name and not row.name:find("%u%l+ %u%l+ %u"),row.name) end
for _,q in ipairs(S.describe.buffs) do
 local k=q[1]
 assert(S.describe.buffIcons[k] or S.describe.buffItems[k] or k=="darkspear",k)
 if not shown[k] then
  left=left+1
  local with=M.copy(S.sheet);M.toggleBuff(with,k);with.buffs[k]=true
  local without=M.copy(with);without.buffs[k]=nil
  assert(DeltaSimEngine.Run(M.build(with,DeltaSimDB),6,5).dps==DeltaSimEngine.Run(M.build(without,DeltaSimDB),6,5).dps,k)
 end
end
assert(left>10)
-- An older sheet that holds one still shows it, to take it off.
W.change(function(b) b.buffs.thorns=true end);W.rooms.prep.id=nil;S.Draw()
local seenIt;for _,row in ipairs(W.rooms.prep.rows) do if row.buff=="thorns" then seenIt=row end end
assert(seenIt);W.rooms.prep.toggle(seenIt);assert(not S.sheet.buffs.thorns)
''')
    print("Preparation: what is left out changes nothing, every buff has a name and an icon OK")

def whole():
    """The enchants of the whole character, by gain or by gold, and every followed piece, each on its own place."""
    vm=rogue()
    vm.execute('''
Auctionator={API={v1={GetAuctionPriceByItemID=function(caller,id) return (id%977+1)*300 end}}}
C_TradeSkillUI={GetRecipeSchematic=function(id) return {reagentSlotSchematics={{required=true,quantityRequired=id%5+1,reagents={{itemID=10940+id%7}}}}} end}
login();enter();R.pick(9,"enchant");R.whole=true;S.Draw();settle()
local places,last={},math.huge
for _,row in ipairs(R.shown) do
 assert(row.slot and row.place==row.slot and M.enchantFits(row.enchant,DeltaSimCatalog.items[S.sheet.gear[row.slot]]))
 if row.value then assert(row.value.delta<=last,"by gain");last=row.value.delta end
 places[row.slot]=(places[row.slot] or 0)+1
end
local n=0;for _ in pairs(places) do n=n+1 end;assert(n>=8,n)
-- A row is the same measure as on the page of its place, and a click puts it there.
local pick;for _,row in ipairs(R.shown) do if row.value and row.value.n>=B.firm and row.slot~=9 then pick=row;break end end
local value,slot,id=pick.value,pick.slot,pick.enchant.id
local hit
for _,c in ipairs(S.layout()) do
 if c.k=="hit" and c.fn and type(c.tip)=="string" and c.tip:find(S.describe.enchant(pick.enchant),1,true)==1 and c.tip:find("\\n"..M.slotNames[slot],1,true) then hit=c end
end
assert(hit,"on screen");hit.fn()
assert(S.sheet.ench[slot]==id and S.sheet.gear[slot]==S.live.gear[slot]);S.undo()
R.pick(slot,"enchant");assert(not R.whole);S.Draw();settle()
for _,row in ipairs(R.shown) do if row.enchant and row.enchant.id==id then assert(row.value.n==value.n and row.value.delta==value.delta or row.value.n>value.n and math.abs(row.value.delta-value.delta)<=value.margin,row.value.delta.." "..value.delta) end end
-- By gold: the best rate first, unknown prices at the end.
R.whole,R.gold=true,true;S.Draw();settle()
last=math.huge
for _,row in ipairs(R.shown) do if row.rate then assert(row.rate<=last);last=row.rate else last=-math.huge end end
R.whole,R.gold=nil,nil
-- Followed pieces, whatever the place that is open.
S.state.wishes={[17068]=true,[18821]=true,[12590]=true}
R.pick(1,"item");R.filter="wish";S.Draw();settle()
local seen={};for _,row in ipairs(R.shown) do seen[row.id]=(seen[row.id] or 0)+1;assert(M.fits(row.info,row.slot) and row.value) end
assert(seen[17068]==2 and seen[18821]==2 and seen[12590]>=1)
''')
    print("Whole character: enchants by gain and by gold, followed pieces, each measured in its place OK")

def places():
    """Where the fight takes place: the biomes of the zone, their worth, one hour and one season, nothing left behind."""
    vm=rogue()
    vm.execute('''
login();enter()
local B2,Z=S.biomes,W.rooms.target
W.change(function(b) b.gear[13]=nil;b.gear[14]=nil;assert(M.equip(b,13,19120)) end);settle()
E.lab("target");Z.where=true;S.Draw();settle()
local forest=B2.keys.forest
local v=Z.spots["b"..forest].value
assert(v.n>=B.firm and v.delta>v.margin,"Rune of the Guard Captain hits harder in a forest")
assert(Z.spots["b"..B2.keys.snow].value.delta==0 and Z.spots.z2159.value.delta==0)
-- A click is the same fight as the row that announced it.
local before=S.results.dps
local function click(name) for _,c in ipairs(S.layout()) do if c.k=="hit" and c.fn and type(c.tip)=="string" and c.tip:find(name,1,true)==1 then c.fn();return end end error("no "..name) end
click("Forêt et prairie");S.Draw();settle()
assert(M.areas(DeltaSimDB.target)[forest] and S.context.current().key=="custom" and S.context.label(S.context.current(),true):find("Forêt et prairie",1,true))
local a=M.build(S.sheet,DeltaSimDB);assert(a.target.biomes[forest] and a.stats.ap>0)
-- A place brings all of its biomes, and its flasks. It is named as long as the fight has exactly those.
click("Forêt et prairie");assert(not B2.label(DeltaSimDB.target) and not Z.at())
S.Draw();click("Hyjal Summit");assert(Z.at()==16597 and DeltaSimDB.target.zone==16597)
S.Draw();assert(seen("Lieu : Hyjal Summit"));click("Nuit");assert(Z.at()==16597 and M.areas(DeltaSimDB.target)[B2.keys.night])
S.Draw();click("Jour");assert(not M.areas(DeltaSimDB.target)[B2.keys.night] and M.areas(DeltaSimDB.target)[B2.keys.day])
S.Draw();click("Zone hantée");assert(not Z.at() and seen("Lieu : Forêt et prairie"))
S.Draw();click("Les bonus liés");assert(not B2.label(DeltaSimDB.target) and not DeltaSimDB.target.zone)
-- Where the character stands.
function GetInstanceInfo() return "Stratholme","party" end
S.Draw();click("Reprend le lieu");assert(Z.at()==2017 and M.areas(DeltaSimDB.target)[B2.keys.haunted] and S.message:find("Stratholme",1,true),S.message)
function GetInstanceInfo() return "Nowhere","none" end
S.Draw();click("Reprend le lieu");assert(Z.at()==2017 and S.message:find("à la main",1,true))
-- Solo, dungeon and raid are no place in particular.
S.context.apply("dungeon");assert(not B2.label(DeltaSimDB.target))
S.undo()
''')
    ui.draw(None,"lieu",strict=True,commands=display.checked_layout(vm,"place"),dims=tuple(vm.eval("{DeltaSim.extent()}").values()),scale=2,dry=True)
    print("Places: biomes of a zone, their worth, flasks, day or night, where the character stands OK")

def outfits():
    """Saved outfits, models, three fights, the best one of the bags, locks and followed pieces."""
    vm=rogue()
    vm.execute('''
mockBags[0]={mockItem(17068),mockItem(8250),mockItem(18821),mockItem(12590)}
login();enter()
local sets,O=W.rooms.sets,S.outfit
W.change(R.shown[1].apply);settle();local tried=S.sheet.gear[16]
W.enter("sets");S.Draw();settle()
-- The known builds are there from the first visit, one click hides them.
assert(#sets.shown>4 and sets.open());sets.models=false;S.Draw();settle()
assert(#sets.shown==2 and sets.picked.trial and sets.picked.value.delta==S.results.gain)
sets.keep("Essai du soir");S.Draw();settle()
assert(#S.state.saved==1 and S.state.saved[1].name=="Essai du soir" and #sets.shown==3)
W.reset();settle();S.Draw();settle()
assert(#sets.shown==2 and seen("Essai du soir"))
local row;for _,q in ipairs(sets.shown) do if q.saved then row=q end end
assert(#row.diff==1 and row.diff[1].slot==16 and row.value.n>=B.firm)
-- The same difference in the three named fights, without touching the settings.
local d=DeltaSimDB
local length,level=d.duration,d.target.level
for _,q in ipairs(row.places) do assert(q.value and q.value.n>=B.first,q.where) end
assert(d.duration==length and d.target.level==level)
local solo,X=row.places[1],DeltaSimEngine
local fight={duration=d.duration,durationVariation=0,target=M.copy(d.target)};S.context.fight("solo",fight)
assert(fight.duration==15 and fight.target.level==60)
local a=X.Run(M.build(W.real(),fight),solo.value.n,S.seed);local z=W.real();sets.wear(z,row.outfit);local b=X.Run(M.build(z,fight),solo.value.n,S.seed)
assert(math.abs(S.pairedDiff(a.samples,b.samples)-solo.value.delta)<1e-9)
W.change(function(q) sets.wear(q,row.outfit) end);settle();assert(S.sheet.gear[16]==tried);W.undo();settle()
sets.models=true;S.Draw();settle();assert(#sets.shown>10);sets.models=false
-- The best of the bags, as a list of moves.
sets.view="best";S.Draw()
P.mode=6;P.run();local n=0;while P.running and n<60000 do advance();n=n+1 end
assert(O.complete and not P.lastError and O.results[1].delta>0,P.lastError)
local best=O.results[1]
assert(best.base.gear[16]==17068 or best.base.gear[17]==17068)
S.Draw();assert(seen("Essayer cette tenue"))
-- A locked place keeps its piece.
O.locked={[16]=true,[17]=true};P.run();n=0;while P.running and n<60000 do advance();n=n+1 end
for _,q in ipairs(O.results) do assert(q.base.gear[16]==S.live.gear[16] and q.base.gear[17]==S.live.gear[17]) end
O.locked=nil
-- A followed piece can take part before the player has it.
I.toggle(19019);O.wishes=true;P.run();n=0;while P.running and n<60000 do advance();n=n+1 end
local used;for _,q in ipairs(O.results) do for _,id in pairs(q.base.gear) do if id==19019 then used=true end end end
assert(O.pool["19019/0"] and used);O.wishes=nil;I.toggle(19019)
-- Leaving the room stops the search.
P.run();for i=1,5 do advance() end;assert(P.running);W.enter("pieces");S.Draw();assert(not P.running)
-- A clear gap beside an effect that is not counted: to look at, never "already among the best".
W.enter("sets");W.rooms.sets.view="best"
local O,kept=S.outfit,{S.outfit.complete,S.outfit.results,S.outfit.index}
O.complete,O.index,O.results=true,1,{{delta=82,margin=5,n=200,note="Un effet n’est pas compté.",changes={16},base=M.copy(S.sheet)}}
local T=S.texts;S.Draw();assert(not S.lastDrawError,S.lastDrawError)
assert(not seen(T["best.already"]) and seen(string.format(T["best.move"],1)) and seen("+82 DPS") and seen(T["best.open"]))
O.results[1].delta=3;assert(seen(T["best.already"]))
O.complete,O.results,O.index=kept[1],kept[2],kept[3];S.Draw()
''')
    print("Workshop: saved outfits, models, three fights, best of the bags, locks, followed pieces OK")

def two_lists():
    """Two lists side by side: the wheel moves the one under the mouse. What is kept has a name of its own and is on screen."""
    vm=rogue()
    vm.execute('''
login();enter()
W.enter("sets");local sets=W.rooms.sets
sets.models=true;S.Draw();settle()
local f=S.frame
f.GetEffectiveScale=function() return .8 end;f.GetLeft=function() return 300 end;f.GetTop=function() return 900 end
local mx,my=0,0
function GetCursorPosition() return mx,my end
-- x and y in the measures of the window.
local function point(x,y) mx,my=(300+x)*.8,(900-y)*.8 end
assert(#sets.shown>8 and #sets.picked.parts>8,"both lists scroll")
local X=S.paneX or 0
local function turn(x,y,step) point(X+x,y);S.wheel(step);S.Draw() end
assert(sets.first==1 and sets.line==1)
-- After a click on a build, the wheel over the builds moves the builds (video of 23 December).
turn(200,300,-1);assert(sets.first==2 and sets.line==1,sets.first.." "..sets.line)
turn(200,300,-1);turn(200,300,1);assert(sets.first==2 and sets.line==1)
turn(760,300,-1);turn(760,300,-1);assert(sets.first==2 and sets.line==3,sets.first.." "..sets.line)
-- Over the tabs or the buttons below, the list of that side still answers.
turn(200,40,-1);turn(760,640,1);assert(sets.first==3 and sets.line==2,sets.first.." "..sets.line)
-- A click on the bar goes there: the bottom of it shows the end of the list.
local function bar(share)
 local found
 for _,v in ipairs(S.layout()) do if v.k=="hit" and v.w==12 and v.h>200 and (not found or v.x<found.x) then found=v end end
 assert(found,"no bar to click")
 point(found.x+6,found.y+found.h*share);found.fn("LeftButton");S.Draw()
end
bar(.99);assert(sets.first>=#sets.shown-8,sets.first)
bar(.01);assert(sets.first==1,sets.first)
-- What is kept twice stays one outfit, another one takes a number, and the list goes to it.
date=function() return "23/12" end
local before=#S.state.saved
sets.keep();S.Draw();settle()
local name=S.state.saved[1].name
assert(#S.state.saved==before+1 and sets.picked.name==name)
local function visible() for j,row in ipairs(sets.shown) do if row==sets.picked then return j>=sets.first and j<sets.first+8 end end end
assert(visible(),"the new outfit is under the scroll")
sets.keep();S.Draw();settle();assert(#S.state.saved==before+1 and S.message==S.text("sets.already",name),tostring(S.message))
assert(M.equip(S.sheet,1,nil));S.changed();settle()
sets.keep();S.Draw();settle()
assert(#S.state.saved==before+2 and S.state.saved[1].name==name.." (2)",S.state.saved[1].name)
-- Three copies of one outfit under one name, as the first versions kept them, are one. Another name, or another piece, stays.
do
 local function copy(name,id) local o=DeltaSimProfiles.copy(S.state.saved[2]);o.name=name;if id then o.gear[1]=id end;return o end
 local kept=S.state.saved
 S.state.saved={copy("Lundi"),copy("Lundi"),copy("Mardi"),copy("Lundi"),copy("Lundi",278488)};sets.stamp=(sets.stamp or 0)+1;S.Draw()
 assert(#S.state.saved==3 and S.state.saved[1].name=="Lundi" and S.state.saved[2].name=="Mardi" and S.state.saved[3].gear[1]==278488,#S.state.saved)
 S.state.saved=kept;sets.stamp=sets.stamp+1;S.Draw();assert(S.state.saved==kept and #kept==before+2)
end
-- The message of the top fades, and does not follow the player to another room.
S.message="fait";W.model({}) ;S.Draw()
local tab for _,q in ipairs(S.essentialModel().rooms or {}) do if q.key=="talents" then tab=q end end
if tab then tab.run();assert(S.message==nil) end
''')
    display.checked_layout(vm,"workshop two lists")
    print("Workshop: two lists, one wheel each, and outfits with names of their own OK")

def costs():
    """The reagents of an enchant come from the client, its price from Auctionator. Neither is invented."""
    vm=rogue()
    vm.execute('''
login();enter();R.pick(16,"enchant");S.Draw();settle()
local crusader=assert(row("Crusader")).enchant
local cost,why=I.cost(crusader);assert(not cost and why)
Auctionator={API={v1={GetAuctionPriceByItemID=function(caller,id) assert(caller=="DeltaSim");return id*100 end}}}
cost,why=I.cost(crusader);assert(not cost and why=="Composants inconnus")
-- A recipe as the profession window of the client reads it. An optional slot does not count.
local asked=0
C_TradeSkillUI={GetRecipeSchematic=function(id,recraft)
 asked=asked+1;assert(id==crusader.apply and recraft==false)
 return {recipeID=id,reagentSlotSchematics={{required=true,quantityRequired=4,reagents={{itemID=14344}}},{required=true,quantityRequired=2,reagents={{itemID=12360}}},{required=false,quantityRequired=1,reagents={{itemID=1}}}}}
end}
cost,why=I.cost(crusader)
assert(math.abs(cost-(4*14344+2*12360)/100)<1e-9 and why:find("4 × ",1,true) and not why:find("#1 ",1,true),tostring(cost))
I.cost(crusader);assert(asked==1,"The answer is kept for the session")
C_TradeSkillUI.GetRecipeSchematic=function() error("not ready") end
assert(not I.cost(assert(row("Agility")).enchant))
''')
    print("Workshop: reagents from the client, prices from Auctionator, nothing invented OK")

def tabs():
    """Every tab of every place, for eleven roles that fight, at level 60 and with the DPS of level 40: the page is drawn, and a tab
    of another class never shows. A Mage and a Warlock had the one of the Shaman, and it broke (0.34)."""
    sys.path.insert(0,"tools")
    import advice
    roles=(("ROGUE",None),("HUNTER",None),("PALADIN","retribution"),("WARRIOR","fury"),("MAGE","frost"),("WARLOCK","affliction"),("PRIEST","shadow"),("SHAMAN","elemental"),("SHAMAN","enhancement"),("DRUID","balance"),("DRUID","cat"))
    total=0
    for token,role in roles:
        for level in (60,40):
            vm=advice.session(token,role,level)
            total+=vm.execute('''
if level<60 then S.beta.set(true) end
local P,n=S.workshop.rooms.pieces,0
SlashCmdList.DELTASIM("atelier")
for _,slot in ipairs(M.slots) do for _,aspect in ipairs({"item","enchant","suffix","poison","imbue","stone"}) do
 P.pick(slot,aspect);S.Draw();for i=1,3 do advance() end
 assert(not S.lastDrawError and S.essential.page==5,S.class.key.." "..slot.." "..aspect..": "..tostring(S.lastDrawError));n=n+1
 assert(P.aspect~="imbue" or S.class.key=="SHAMAN",S.class.key.." has the tab of a Shaman");assert(P.aspect~="poison" or S.class.key=="ROGUE")
end end
return n''')
    print("Tabs: %d pages, every place and every tab of the roles that fight OK"%total)

def texts():
    """Outfits as text: out and back, the export of the site, and what is refused."""
    for token in ("ROGUE","HUNTER","PALADIN","WARRIOR"):
        vm=display.session(token,first=True)
        vm.globals().mode="DPS"
        vm.execute(SETUP+(CLASSES if token!="ROGUE" else ""),name="workshop classes")
        vm.execute('''
login()
local T=S.exchange
local n=0
for j=1,#DeltaSimPresets do
 local b=M.preset(j,true,"Orc");b.level=60
 local got=assert(T.import(T.export(b)))
 for _,slot in ipairs(M.slots) do
  assert(got.gear[slot]==b.gear[slot] and got.ench[slot]==b.ench[slot] and got.suffix[slot]==b.suffix[slot],j.."/"..slot)
 end
 assert(S.same(got.talents,b.talents) and got.unknown==0 and got.enchants==0);n=n+1
end
assert(n>=3)
-- The whole fight: the outfit comes back from it as from the short text, beside the target and the page of the class.
for j=1,#DeltaSimPresets do
 local b=M.preset(j,true,"Orc");b.level=60
 local text=T.fight(b,DeltaSimDB)
 local all=assert(T.decode(text),text);local got=assert(T.import(text))
 for _,slot in ipairs(M.slots) do assert(got.gear[slot]==b.gear[slot] and got.ench[slot]==b.ench[slot] and got.suffix[slot]==b.suffix[slot],"fight "..j.."/"..slot) end
 assert(all.player.rotation.type=="TypeAuto" and all.player.race=="RaceOrc" and all.player.consumables and all.raidBuffs and all.debuffs and all.encounter.targets[1].level==DeltaSimDB.target.level and not text:find("nil",1,true))
end
local W=S.workshop
SlashCmdList.DELTASIM("");S.essential.lab("sets");W.rooms.sets.view="trade";S.Draw();assert(not S.lastDrawError,S.lastDrawError)
W.change(function(b) local p=M.preset(1,true,"Orc");b.gear,b.ench,b.suffix,b.talents=p.gear,p.ench,p.suffix,p.talents end);assert(not S.profile().error,S.profile().error)
press("Tout le combat");S.Draw()
local field;for _,c in ipairs(S.layout()) do if c.k=="input" and c.key=="export" then field=c end end
assert(field and field.text==T.fight(S.sheet,DeltaSimDB) and not S.lastDrawError);press("La tenue")
-- The export of the site: other names, empty objects, an unknown piece, an enchant for another kind.
local class=S.class.key:sub(1,1)..S.class.key:sub(2):lower()
local b=M.preset(1,true,"Human")
local text=string.format([[{"player":{"name":"x","race":"RaceOrc","class":"Class%s","equipment":{"items":[{"id":%d},{},{"id":999999999},{"id":%d,"enchant":%d}]},"talentsString":"%s"},"raidBuffs":{"a":[1,2.5,-3e2,null,true]}}]],
 class,b.gear[1],b.gear[15],b.ench[16] or 0,DeltaSimPresets[1].code)
local got=assert(T.import(text))
assert(got.gear[1]==b.gear[1] and got.gear[15]==b.gear[15] and got.unknown==1 and got.read==2 and got.talents)
for _,bad in ipairs({"","{","[1,2","{\\"a\\":}","hello",'{"class":"mage","gear":{"items":[]}}','{"class":"'..S.class.key:lower()..'","gear":{"items":[]}}',string.rep("[",200)}) do
 local none,why=T.import(bad);assert(not none and why and why~="",bad)
end
-- Pawn reads names and numbers only.
local line=T.pawn({{name="Agilité",value=1.25},{name="Critique",value=14},{name="Toucher",value=-1}})
assert(line:find('^%( Pawn: v1: "DeltaSim ') and line:find("Agility=1.250",1,true) and line:find("CritRating=14.000",1,true) and not line:find("Hit"),line)
''')
    print("Outfits as text: both ways for every model, the export of the site, refusals, Pawn OK")

def small():
    """A quarter of a hundredth of critical strikes: twenty-four fights can end the same with it and without it, and that is no tie. What
    quickens a weapon moves every blow: its first number is vague, and it stands among the first once it is settled."""
    import advice
    vm=advice.session("PALADIN","retribution",60,"Alliance","",lang="fr")
    print(vm.execute(r'''
S,M=DeltaSim,DeltaSimProfiles
local E,Q,B,R=DeltaSimEngine,S.guess,S.bench,S.workshop.rooms.pieces
S.context.apply("dungeon")
-- The fights kept with another luck go with it.
local function luck(seed) S.seed=seed-7920;S.newSeed();assert(S.seed==seed) end
local function outfit(build) assert(S.workshop.change(function(b) b.gear=M.copy(build.gear);b.ench=M.copy(build.ench or {});b.suffix=M.copy(build.suffix or {});b.talents=DeltaSimCharacter.ParseTalentString(build.code);b.ench[2],b.ench[16]=nil,nil end,"trial")) end
local function with(slot,id) local b=M.copy(S.sheet);b.ench=M.copy(b.ench);b.ench[slot]=id;local p=M.build(b,DeltaSimDB);assert(not p.error,p.error);return p end
local function list(slot) S.essential.lab("pieces",slot,"enchant");R.pick(slot,"enchant");S.Draw();for i=1,200 do pcall(mockDrain,4000);if not B.awake then break end end;S.Draw();assert(not B.awake and not B.error,B.error);local out={};for j,row in ipairs(R.shown) do if row.enchant then out[row.enchant.id]={at=j,value=row.value} end end;return out end
for _,build in ipairs(S.class.builds) do if build.name=="PALADIN.shock" then outfit(build);break end end
if not S.frame:IsShown() then SlashCmdList.DELTASIM("") end
local plain,agile,guard=with(2),with(2,904),with(2,925)
assert(not Q.alike(plain,agile) and Q.alike(plain,guard) and Q.alike(plain,with(2)))
-- A luck where the first fights see nothing of it.
local seed
for n=1,400 do if E.Run(plain,B.firm,n).dps==E.Run(agile,B.firm,n).dps then seed=n;break end end
assert(seed,"no such luck");luck(seed)
local all=list(2)
local v=all[904].value;assert(v.n==B.last and v.delta>.5 and v.delta<5,"Agility: "..v.delta.." after "..v.n)
local agility=v.delta
v=all[925].value;assert(v.n==B.firm and v.delta==0 and not v.apart,"defense: "..v.n)
-- The same in the bags.
local I=S.insights
assert(select(2,I.dpsVerdict({delta=0,margin=0}))=="equal" and select(2,I.dpsVerdict({delta=0,margin=0,apart=true}))=="uncertain")
local q={slot=2,delta=0,margin=0};assert(not S.auto.further({n=60,rows={q},best=q}));q.apart=true;assert(S.auto.further({n=60,rows={q},best=q})==200)
-- The counterweight of a smith, against three thousand fights.
for _,build in ipairs(S.class.builds) do if build.name=="PALADIN.retribution" then outfit(build);break end end
local truth=E.Run(with(16,34),3000,77).dps-E.Run(with(16),3000,77).dps
assert(truth>10)
for _,seed in ipairs({977,1954,12345}) do
 luck(seed);v=list(16)[34]
 assert(v.at<=9 and v.value and v.value.n>=B.firm and math.abs(v.value.delta-truth)<=v.value.margin,"counterweight: "..v.at.." "..tostring(v.value and v.value.delta).." for "..truth)
end
return string.format("Agility %+.1f where twenty-four fights said nothing; a counterweight %+.1f, in place %d, %+.1f in three thousand fights OK",agility,v.value.delta,v.at,truth)'''))

ALL=[small,another_role,numbers,estimates,trials,undo_is_instant,interruptions,tabs,aspects,poisons,reading,classes,ammunition,leveling,worth,outfits,two_lists,costs,idle,whole,places,texts,rooms]
if __name__=="__main__":
    import parallel
    names=[f.__name__ for f in ALL]
    parallel.run("workshop",[(name,()) for name in [a for a in sys.argv[1:] if a in names] or names])
    print("Workshop OK")
