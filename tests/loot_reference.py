"""Compare item substitutions built by the UI and WoWSims on the same gear."""
import json,sys
from pathlib import Path
import ui

# A level 60 Rogue with the window open, as in the suites.
g=ui.bind(ui.client()).globals()
ui.l.execute("initMock()")
g.checkOffhand="--offhand" in sys.argv
ui.l.execute("""
local S,L=DeltaSim,DeltaSim.loot
local E=DeltaSimEngine
local function plan(id)
 local item=assert(L.parse("item:"..id..":0:0:0:0:0:0"))
 local r,jobs=L.plan(item)
 assert(#r.notes==0 and #jobs==3)
 return jobs
end
local enchanted,ring=plan(17068),plan(280212)
-- Two historical controls without Crusader, built manually outside the loot comparison.
local weapon={enchanted[1]}
for j=2,3 do
 local b=L.baseline()
 local slot=j+14
 assert(DeltaSimProfiles.equip(b,slot,17068))
 b.ench[slot]=nil
 weapon[j]=DeltaSimProfiles.build(b,DeltaSimDB)
end
assert(weapon[2].equipment[16]==17068 and weapon[3].equipment[17]==17068)
assert(not weapon[2].enchants.mh and not weapon[3].enchants.oh)
assert(enchanted[2].enchants.mh==1900 and enchanted[3].enchants.oh==1900)
assert(ring[2].equipment[11]==280212 and ring[3].equipment[12]==280212)
local baseline
rows={}
local cases=checkOffhand and {weapon[1],enchanted[3]} or {weapon[1],weapon[2],weapon[3],enchanted[2],enchanted[3],ring[2],ring[3]}
for i,p in ipairs(cases) do
 local result=E.Run(p,checkOffhand and 8000 or 2000,12345)
 baseline=baseline or result
 local diff,margin=S.pairedDiff(baseline.samples,result.samples,nil,2)
 rows[i]={lua=result.dps,sd=result.stdev,delta=diff,margin=margin}
end
""")
if g.checkOffhand:
    print("Deathbringer OH (Crusader), 8000 trials",g.rows[2].delta,"+/-",g.rows[2].margin)
    sys.exit(0)
rows=[dict(g.rows[i].items()) for i in range(1,8)]
refs=json.loads(Path("tests/reference_loot.json").read_text(encoding="utf-8"))
assert len(rows)==len(refs)
for r,ref in zip(rows,refs):
    assert ref["N"]==2000
    r.update(name=ref["Name"],go=ref["Dps"],go_sd=ref["SD"],go_delta=ref["Dps"]-refs[0]["Dps"])
    print(r["name"],r["lua"],r["delta"],r["margin"],r["go_delta"])
Path("tests/loot_comparison.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
