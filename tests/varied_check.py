"""Same 95 cases with the fight length drawn within 5 s of the nominal one, from tests/varied_refs.json and
tests/warrior_varied_refs.json.
A fixed length lets mana-starved rotations hinge on a few points of mana in either engine."""
import json,os,statistics,sys
from pathlib import Path
import casters,modules
from check import luck

TOKENS=("HUNTER","PALADIN","WARRIOR")
def compare(n):
    shared,own=[json.loads(Path("tests/%s_refs.json"%name).read_text(encoding="utf-8")) for name in ("varied","warrior_varied")]
    rows=[];base={}
    for token in TOKENS:
        vm=modules.load(token);g=vm.globals()
        M,E=g.DeltaSimProfiles,g.DeltaSimEngine
        presets={(b.style,b.tier):i for i,b in g.DeltaSimClasses.active.builds.items()}
        for x in own if token=="WARRIOR" else shared:
            if token!="WARRIOR" and bool(x["Pet"])!=(token=="HUNTER"):continue
            tier=x["GearName"];variant=tier not in ("pre","bis")
            b=M.preset(presets[x["Name"],"pre" if variant else tier],x["Buffed"],"Human")
            if variant:
                for slot,v in zip(M.slots.values(),x["Gear"]["items"]):
                    b.gear[slot]=v.get("id");b.ench[slot]=v.get("enchant")
            p=M.build(b,vm.table_from(dict(duration=x["Duration"],durationVariation=5)))
            assert not p.error,p.error
            r=E.Run(p,n,luck(x["Name"],x["Duration"],x["Buffed"]))
            row=dict(token=token,name=x["Name"],gear=tier,buffed=x["Buffed"],duration=x["Duration"],lua=r.dps,go=x["DPS"],
                     error=100*(r.dps/x["DPS"]-1),n=n,wowN=x["N"],revision=x["Revision"])
            if variant:
                one=base[x["Name"]];row.update(delta=r.dps-one["lua"],reference=x["DPS"]-one["go"])
            elif tier=="pre" and x["Buffed"] and x["Duration"]==180:base[x["Name"]]=row
            rows.append(row)
    for token in TOKENS:
        sel=[r for r in rows if r["token"]==token];d=[r for r in sel if "delta" in r]
        print(token,len(sel),"mean abs error %.2f%% max %.2f%%"%(statistics.mean(abs(r["error"]) for r in sel),max(abs(r["error"]) for r in sel)),
              "delta error %.2f DPS, max %.1f"%(statistics.mean(abs(r["delta"]-r["reference"]) for r in d),max(abs(r["delta"]-r["reference"]) for r in d)))
    return rows

if __name__=="__main__":
    n=int(os.getenv("RS_SAMPLES",1000 if "--save" in sys.argv else 300))
    # --casters: only the classes that fight with spells, from their own files (casters.py).
    if "--mana" not in sys.argv:casters.compare("varied",n,None,"--save" in sys.argv)
    if "--casters" in sys.argv:sys.exit()
    rows=compare(n)
    if os.getenv("RS_DETAILS"):
        for r in rows:
            if r["name"]==os.getenv("RS_DETAILS"):print(r["gear"],r["duration"],r["buffed"],"%.1f vs %.1f %+.1f%%"%(r["lua"],r["go"],r["error"]),("delta %+.1f vs %+.1f"%(r["delta"],r["reference"])) if "delta" in r else "")
    if "--save" in sys.argv:
        assert n==1000 and len(rows)==95 and all(r["wowN"]==(5000 if r["token"]=="WARRIOR" else 1000) for r in rows)
        Path("tests/varied_results.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")
