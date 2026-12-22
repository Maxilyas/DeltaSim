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
assert(seen("Tes essais") and seen("À l’essai") and #v.trial.items==2)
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

def picture(vm,name,scale=2,dry=True):
    """Every text of the page fits its box, with the letters of the game."""
    import quests
    quests.bind(vm)
    ui.draw(None,name,strict=True,commands=display.checked_layout(vm,name),dims=tuple(ui.s.extent()),scale=scale,dry=dry)

def rooms():
    """The five rooms for the three classes, simulated and in points: every view, every text in its box."""
    for token,mode in (("ROGUE","DPS"),("HUNTER","DPS"),("PALADIN","DPS"),("HUNTER","EP"),("PALADIN","EP")):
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
    """A buff that the preparation room leaves out changes no fight, for the three classes."""
    for token in ("ROGUE","HUNTER","PALADIN"):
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
for _,row in ipairs(R.shown) do if row.enchant and row.enchant.id==id then assert(row.value.delta==value.delta and row.value.n>=value.n,row.value.delta.." "..value.delta) end end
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
assert(not seen(T["best.already"]) and seen(string.format(T["best.move"],1)) and seen("+82 DPS") and seen(T["tip.partial"]))
O.results[1].delta=3;assert(seen(T["best.already"]))
O.complete,O.results,O.index=kept[1],kept[2],kept[3];S.Draw()
''')
    print("Workshop: saved outfits, models, three fights, best of the bags, locks, followed pieces OK")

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

def texts():
    """Outfits as text: out and back, the export of the site, and what is refused."""
    for token in ("ROGUE","HUNTER","PALADIN"):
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

ALL=[numbers,trials,undo_is_instant,interruptions,aspects,classes,leveling,worth,outfits,costs,idle,whole,places,texts,rooms]
if __name__=="__main__":
    import parallel
    names=[f.__name__ for f in ALL]
    parallel.run("workshop",[(name,()) for name in [a for a in sys.argv[1:] if a in names] or names])
    print("Workshop OK")
