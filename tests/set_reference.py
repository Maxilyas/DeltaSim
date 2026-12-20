"""Match six threshold crossings to the pinned Forever Go simulation."""
import json
from pathlib import Path
from check import runtime
g=runtime().globals()
M=g.RogueSimProfiles
refs=json.loads(Path("tests/reference_sets.json").read_text(encoding="utf-8"))
edits=[{9:None,10:None},{9:None},{},{5:226825},{5:226825,6:226832},{9:None,10:226828}]
rows=[]
for ref,swap in zip(refs,edits,strict=True):
    b=M.preset(3,True)
    for slot,item in swap.items():
        assert M.equip(b,slot,item) is True
    p=M.build(b)
    assert not p.error
    assert (f"{p.sets[143]} Devilsaur / {p.sets[1676]} Darkmantle")==ref["Name"]
    for key,v in (("hit",ref["Pseudo"][12]),("spellHit",ref["Pseudo"][13]),("ap",ref["Stats"][14])):
        assert abs(p[key]-v)<1e-6,(key,p[key],v)
    r=g.RogueSimEngine.Run(p,ref["N"],12345)
    source=r.abilities["Rogue Armor Energize"]
    energy=source.casts if source else 0
    go=ref["Actions"].get("energy_27788",[0,0])
    print(ref["Name"],p.hit,p.ap,"proc",energy,go[0],"dps",r.dps,ref["Dps"],flush=True)
    assert abs(go[0]*20-go[1])<1e-6
    assert (energy>0)==(go[0]>0)==(p.sets[1676]>=4)
    assert abs(energy-go[0])<0.6
    assert abs(r.dps/ref["Dps"]-1)<.02
    rows.append(dict(name=ref["Name"],hit=p.hit,ap=p.ap,energy=energy,go_energy=go[0],lua=r.dps,go=ref["Dps"],n=ref["N"]))
Path("tests/set_comparison.json").write_text(json.dumps(rows,indent=2)+"\n",encoding="utf-8")
