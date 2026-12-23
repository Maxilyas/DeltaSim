"""The outfit to aim for: legal, reachable, better than any single piece, measured on its own fights, and
kept as a target. Add --zip <archive>, or the names of functions to run."""
import sys
import display,goals,workshop,ui

SETUP=workshop.SETUP+'''
function prepare(gear)
 DeltaSimDB.goalsAuto=true
 SlashCmdList.DELTASIM("");E.navigate(2);S.Draw();search()
 G,P,O,N=S.goals,S.planner,S.outfit,S.ideal
 W,B=S.workshop,S.bench
end
function room() E.navigate(5);E.lab("sets");W.rooms.sets.view="best";S.Draw() end
function find(scope,ranks)
 room();N.choose(scope);N.withRanks(ranks);N.start()
 local n=0
 while (N.waiting or P.running) and n<60000 do advance();n=n+1 end
 assert(not P.lastError and not O.reason and O.complete,tostring(P.lastError)..tostring(O.reason))
 S.Draw();assert(not S.lastDrawError,S.lastDrawError)
 return O.results[1]
end
-- Only pieces that exist for this character, each worn as often as it can be had.
function legal(row,free,ranks)
 local uses={}
 for _,slot in ipairs(M.slots) do
  local id=row.base.gear[slot]
  if id then
   assert(M.canEquip(row.base.gear,slot,id));uses[id]=(uses[id] or 0)+1
   local worn=S.live.gear[slot]==id
   for _,v in ipairs(L.bags) do worn=worn or v.id==id end
   for _,old in pairs(S.live.gear) do worn=worn or old==id end
   if not worn then
    local src=G.from(id,free,ranks) or S.insights.traded(id) and {10}
    assert(src or not DeltaSimSources.items[id],DeltaSimCatalog.items[id].name.." is out of reach")
    assert(uses[id]==1 or not DeltaSimCatalog.items[id].unique and src and src[1]~=5,"twice "..id)
   end
  end
 end
end
'''
def session(token="ROGUE",model=3,length=20):
    vm=display.session(token,first=True)
    g=vm.globals();g.mockGoals=True;g.mode="DPS";g.length=length;g.model=model
    vm.execute(SETUP+(workshop.CLASSES if token!="ROGUE" else ""),name="ideal setup")
    if token!="ROGUE":
        # The published outfit without half of its pieces: something to find.
        vm.execute('gearT={};for s,id in pairs(DeltaSimPresets[model].gear) do if s==16 or s==18 or s==2 or s==15 or s==6 or s==8 or s==9 then gearT[s]=id end end')
    vm.execute('''login()
if S.sheet.needsTalents then local p=M.preset(model,true,S.sheet.race);p.gear,p.ench,p.suffix=M.copy(S.sheet.gear),M.copy(S.sheet.ench),M.copy(S.sheet.suffix);S.replace(p) end
prepare()''')
    return vm

def rogue():
    vm=session()
    vm.execute('''
local before=serialize(S.live.gear)
local r=find("free")
legal(r,true)
-- Better than the best single piece, and exactly what the engine says of this outfit.
local top=0;for _,row in ipairs(G.rows) do local v=row.value;if v and G.from(row.item.id,true) and v.delta>top then top=v.delta end end
assert(r.delta>top+r.margin and r.n==200,r.delta.." "..top)
local a,b=M.build(L.baseline(),DeltaSimDB),M.build(r.base,DeltaSimDB)
local x,y=DeltaSimEngine.Run(a,400,99),DeltaSimEngine.Run(b,400,99)
local delta,margin=S.pairedDiff(x.samples,y.samples,400)
assert(math.abs(delta-r.delta)<=1.6*(margin+r.margin),delta.." "..r.delta)
assert(#r.changes==#O.results[1].changes and before==serialize(S.live.gear))
-- With honor and tokens there is more to choose from. With raids too.
local ranks=find("free",true);legal(ranks,true,true);assert(ranks.delta>=r.delta-r.margin-ranks.margin)
-- A locked place does not move, and the trial is one click away from the sheet.
O.locked={[16]=true,[17]=true};local held=find("free")
assert(held.base.gear[16]==S.live.gear[16] and held.base.gear[17]==S.live.gear[17] and held.delta<r.delta);O.locked=nil
r=find("free");press("Essayer cette tenue")
for _,slot in ipairs(M.slots) do assert(S.sheet.gear[slot]==r.base.gear[slot]) end
S.undo();for _,slot in ipairs(M.slots) do assert(S.sheet.gear[slot]==S.live.gear[slot]) end
''')
    print("Rogue: legal, within reach, better than any piece alone, the number of its own fights, locks OK")

def target():
    vm=session()
    vm.execute('''
S.state.wishes={[19019]=true}
local r=find("free");press("En faire mon but")
local t=assert(S.state.ideal);local n=0
-- The piece followed before can be part of the outfit: it is not added a second time.
for _,slot in ipairs(r.changes) do local id=r.base.gear[slot];if id and id~=19019 and not G.owned()[id] then n=n+1;assert(S.insights.has(id)) end end
assert(#t.added==n and S.insights.has(19019))
E.navigate(2);S.Draw();search();S.Draw()
local p=N.progress();assert(p.all==17 and p.have==17-#p.left and p.gap and math.abs(p.gap.delta-r.delta)<=p.gap.margin+r.margin,p.have)
local a=S.essentialModel().map.aim;assert(a and seen("Tenue visée : "..p.have.." sur 17"),a and a.label)
a.run();assert(E.page==5 and W.room=="sets" and W.rooms.sets.view=="best")
-- One of its pieces is looted: one less to find. Another equipment: the gap is measured again.
mockBags[0][#mockBags[0]+1]=mockItem(p.left[1].id);mockEvent("BAG_UPDATE_DELAYED");mockDrain(60000)
assert(N.progress().have==p.have+1)
gearT[p.left[1].slot]=p.left[1].id;mockEvent("PLAYER_EQUIPMENT_CHANGED",p.left[1].slot);mockDrain(60000)
E.navigate(2);S.Draw();search()
local q=N.progress();assert(q.have==p.have+1 and q.gap and q.gap.delta<p.gap.delta)
-- Kept through a new session, dropped with its own followed pieces only.
local saved=DeltaSimDB
N.drop();assert(not S.state.ideal and S.insights.has(19019));local left=0;for _ in pairs(S.state.wishes) do left=left+1 end;assert(left==1,left)
E.navigate(2);S.Draw();assert(S.essentialModel().map.aim and seen("Ma tenue idéale"))
''')
    print("Target: followed pieces, what is left and its worth, looted and worn pieces, dropped cleanly OK")

def interruptions():
    vm=session(length=15)
    vm.execute("plain=find('free');plain=serialize({plain.base.gear,plain.delta,plain.margin});seed=S.seed")
    plain,seed=vm.globals().plain,vm.globals().seed
    vm=session(length=15);vm.globals().expected,vm.globals().seed=plain,seed
    vm.execute('''
S.seed=seed;E.navigate(2);S.Draw();search()
room();N.choose("free");N.start()
-- A tooltip passes between two series, the page is drawn at any moment.
local n,first=0
while (N.waiting or P.running) and n<60000 do
 advance();n=n+1
 if n%37==0 then S.Draw();assert(not S.lastDrawError,S.lastDrawError) end
 if n==60 then GameTooltip:hover(mockItem(12590)) elseif n==400 then GameTooltip:Hide() end
end
local r=O.results[1]
assert(serialize({r.base.gear,r.delta,r.margin})==expected,"the same outfit and the same number")
-- A fight stops it, and it starts again on demand. So does another room.
N.start();for i=1,50 do advance() end;assert(P.running)
mockCombat=true;mockEvent("PLAYER_REGEN_DISABLED");advance();assert(not P.running);mockCombat=nil;mockEvent("PLAYER_REGEN_ENABLED");SlashCmdList.DELTASIM("");room()
N.start();for i=1,50 do advance() end;assert(P.running);E.lab("talents");S.Draw();assert(not P.running)
''')
    print("Interruptions: the same answer after a tooltip and drawings, stopped by a fight or another room OK")

def classes():
    for token in ("HUNTER","PALADIN","WARRIOR"):
        vm=session(token,1)
        vm.execute('''
local r=find("free",true);legal(r,true,true)
local main,off=DeltaSimCatalog.items[r.base.gear[16]],r.base.gear[17]
assert(not (main and main.hand==4 and off),"both hands")
assert(r.delta>r.margin and #r.changes>=8,#r.changes)
''')
        print(token,"ideal outfit: legal, both hands, a clear gain OK")

def auction():
    # What drops anywhere and binds when it is worn has no place on the map: another player sells it.
    vm=session("HUNTER",1)
    print("Ideal outfit:",vm.execute('''
room();N.choose("all");N.start()
local n=0;while N.waiting and n<60000 do advance();n=n+1 end
local sold,names=0,{}
for _,q in ipairs(N.pool("all")) do
 if q.origin==S.insights.sources[10] then
  assert(S.insights.traded(q.id) and not G.from(q.id,false,N.ranks),q.id.." has a place of its own");sold=sold+1
  names[q.id]=true
 end
end
assert(names[1728],"Teebu's Blazing Longsword, in an outfit of WoWSims, can be bought")
return sold'''),"pieces come from other players OK")

def drawing():
    vm=session()
    vm.execute('''
room();N.choose("all");S.Draw()''')
    def look(name):ui.draw(None,name,strict=True,commands=display.checked_layout(vm,name),dims=tuple(vm.eval("{DeltaSim.extent()}").values()),scale=2,dry=True)
    look("ideal before");vm.execute("G.sign=nil;G.quiet=nil;N.start();S.Draw();assert(N.waiting)");look("ideal waiting")
    vm.execute("local n=0 while not O.best and n<60000 do advance();n=n+1 end;S.Draw()");look("ideal running")
    vm.execute("while P.running do advance() end;S.Draw()");look("ideal done")
    vm.execute('press("En faire mon but");S.Draw()');look("ideal kept")
    vm.execute('E.navigate(2);S.Draw();search();S.Draw()');look("ideal on the map")
    print("Drawing: every state of the search fits OK")

PARTS=("rogue","target","interruptions","classes","auction","drawing")
if __name__=="__main__":
    import parallel
    parallel.run("ideal",[(name,()) for name in [a for a in sys.argv[1:] if a in PARTS] or PARTS])
    print("Outfit to aim for OK")
