"""Measure real addon callbacks in the mock client. No waiting for a real display frame.

The settings page is on screen for the total of the sheet, the best outfit of the bags for the other one.
--baseline measures another revision beside this one, 0.24 or later. The time is the one that the processor gave to this program: another
one that runs at the same time changes nothing."""
import argparse
import math
from statistics import median
from time import process_time
from zipfile import ZipFile
import modules, ui

SETUP = """
local S,M,db=DeltaSim,DeltaSimProfiles,DeltaSimCatalog
local worn=token=="ROGUE" and M.preset(3,true) or DeltaSimClasses.active.builds[1]
function GetInventoryItemID(_,slot) return worn.gear[slot] end
function GetInventoryItemLink(_,slot)
 if worn.gear[slot] then return mockItem(worn.gear[slot],worn.ench[slot]) end
end
if token~="ROGUE" then
 function GetTalentInfo()return nil end
 C_Traits=nil;C_SpecializationInfo=nil
end
local ids={}
for id,i in pairs(db.items) do
 if i.phase==1 and not i.suffix and i.kind and i.kind<=12 then ids[#ids+1]=id end
end
table.sort(ids)
assert(#ids>=60)
mockBags={}
for bag=0,3 do
 mockBags[bag]={}
 for i=1,15 do
  local index=math.floor((bag*15+i-1)*#ids/60)+1
  table.insert(mockBags[bag],mockItem(ids[index]))
 end
end
DeltaSimDB={duration=180,durationVariation=0,iterations=200,budget=5,lootAuto=false}
if token~="ROGUE" then DeltaSimDB.characters={["Mock-1"]={talentString=worn.code}} end
mockEvent("ADDON_LOADED","DeltaSim")
if token=="ROGUE" then DeltaSimDB.talentString=DeltaSimPresets[3].code end
mockEvent("PLAYER_ENTERING_WORLD");mockDrain()
assert(S.read())
S.essential.navigate(4);S.open()
assert(S.live and not S.ep and not S.busy and not S.profile().error)
S.seed=12345
function step()
 mockTime=mockTime+.017
 advance()
 assert(not S.planner.lastError and not S.lastDrawError and not S.auto.lastError,
   S.planner.lastError or S.lastDrawError or S.auto.lastError)
 return S.busy or S.planner.running~=nil
end
"""

def measure(token, outfit, budget):
    vm=modules.load(token)
    g=vm.globals()
    # The mock's os.clock can round to whole milliseconds on Windows.
    g.debugprofilestop=lambda: process_time()*1000
    vm.execute(SETUP)
    g.DeltaSimDB.budget=budget
    s=g.DeltaSim
    step=g.step
    start=process_time()
    if outfit:
        vm.execute('DeltaSim.essential.lab("sets");DeltaSim.workshop.rooms.sets.view="best";DeltaSim.Draw();DeltaSim.planner.run()')
    else:
        s.simulate(False,True,True)
    launch=(process_time()-start)*1000
    assert (s.planner.running if outfit else s.busy)
    frames=[]
    first=None
    for _ in range(50000):
        before=process_time()
        busy=step()
        frames.append((process_time()-before)*1000)
        if first is None and (s.outfit.best if outfit else s.results):
            first=len(frames)
        if not busy:
            break
    assert not busy and first and first<len(frames)
    if outfit:
        p,o=s.planner,s.outfit
        assert len(s.loot.bags)==60 and o.complete and not o.exact
        assert p.candidates>10 and len(o.results)==5 and o.best.n==200
        count,dps=p.candidates,o.best.dps
    else:
        assert s.results.iterations==200 and not s.results.preview
        count,dps=1,s.results.dps
    ranking=tuple((v.key,v.delta,v.margin,v.dps) for v in o.results.values()) if outfit else ()
    return (count,dps,ranking),dict(launch_ms=launch,first=first,frames=len(frames),
                work_ms=launch+sum(frames),p95_ms=sorted(frames)[math.ceil(.95*len(frames))-1],
                max_ms=max(frames))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeat",type=int,default=3)
    parser.add_argument("--classes",nargs="+",default=["ROGUE","HUNTER","PALADIN","WARRIOR"],choices=["ROGUE","HUNTER","PALADIN","WARRIOR","MAGE"])
    parser.add_argument("--budget",type=int,choices=[3,5,8],default=5)
    parser.add_argument("--baseline",help="Optional git archive ZIP of a prior revision, measured the same way")
    parser.add_argument("--same",action="store_true",help="The prior revision must give the same numbers")
    args=parser.parse_args()
    if args.repeat<1:
        parser.error("--repeat must be positive")
    for token in args.classes:
        for outfit in (False,True):
            # Each measurement starts with a new Lua VM and empty fight cache.
            expected=None
            if args.baseline:
                before=[]
                with ZipFile(args.baseline) as z:
                    ui.archive=z
                    try:
                        for _ in range(args.repeat):
                            old,times=measure(token,outfit,args.budget)
                            before.append(times)
                    finally:
                        ui.archive=None
                expected=old if args.same else None
                print(token,"outfit" if outfit else "sheet","before",
                      " ".join(f"{k}={median(r[k] for r in before):.3f}" for k in before[0]),flush=True)
            rows=[]
            for _ in range(args.repeat):
                signature,times=measure(token,outfit,args.budget)
                if expected is not None:
                    assert signature==expected,(token,outfit,signature,expected)
                expected=signature
                rows.append(times)
            count,dps,_=expected
            print(token,"outfit" if outfit else "sheet",f"candidates={count} dps={dps:.3f}",
                  " ".join(f"{k}={median(r[k] for r in rows):.3f}" for k in rows[0]),flush=True)
