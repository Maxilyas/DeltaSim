"""Reproduce the two equipment comparisons with the Go simulator's pre-raid Combat set."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
from check import runtime

refs=json.loads(Path("tests/reference_captures.json").read_text(encoding="utf-8"))

def simulate(i):
    g=runtime().globals()
    m=g.RogueSimProfiles
    b=m.preset(3,True)
    assert m.equip(b,3,8250 if i in (1,3) else 12082) is True
    assert m.equip(b,15,10108 if i==4 else 8259) is True
    b.ench[3]=None
    b.ench[15]=849
    if i==4:
        b.suffix[15]=12733
    if i in (2,3):
        m.target.mob=3
    p=m.build(b)
    assert not p.error and len(p.warnings)==0
    sim=g.RogueSimEngine.Run(p,5000,12345)
    row=dict(ap=p.ap,agi=p.agility,hit=p.hit,spellHit=p.spellHit,lua=sim.dps,n=sim.iterations)
    print(i,row,flush=True)
    return row

with ThreadPoolExecutor(4) as pool:
    rows=list(pool.map(simulate,range(5)))
for row,ref in zip(rows,refs,strict=True):
    assert row["n"]==ref["N"]
    for k,value in dict(ap=ref["Stats"][14],agi=ref["Stats"][1],hit=ref["Pseudo"][12],spellHit=ref["Pseudo"][13]).items():
        assert abs(row[k]-value)<1e-6,(k,row[k],value)
    row.update(name=ref["Name"],go=ref["Dps"])
    assert abs(row["lua"]/row["go"]-1)<.02
for left,right in [(0,1),(2,3),(0,4)]:
    changes=[rows[right][k]-rows[left][k] for k in ("lua","go")]
    print(rows[right]["name"],"RogueSim, WoWSims",changes)
    assert abs(changes[0]-changes[1])<3
Path("tests/capture_comparison.json").write_text(json.dumps(rows,indent=2)+"\n",encoding="utf8")
