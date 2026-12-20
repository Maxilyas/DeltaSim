"""Several identical targets: Lua model vs WoWSims Forever, from tests/multi_refs.json and tests/reference_multi.json."""
import json,os,statistics,sys
from pathlib import Path
import modules
import check

def mana(n):
    data=json.loads(Path("tests/multi_refs.json").read_text(encoding="utf-8"))
    rows=[]
    for token in ("HUNTER","PALADIN"):
        vm=modules.load(token)
        g=vm.globals()
        M,E=g.RogueSimProfiles,g.RogueSimEngine
        presets={(b.style,b.tier):i for i,b in g.RogueSimClasses.active.builds.items()}
        for x in data:
            if bool(x["Pet"])!=(token=="HUNTER"):continue
            b=M.preset(presets[x["Name"],"pre"],True,"Human")
            target=dict(M.copy(M.target).items())
            if x["Targets"]>1:target["count"]=x["Targets"]
            p=M.build(b,vm.table_from(dict(duration=x["Duration"],durationVariation=0,target=vm.table_from(target))))
            assert not p.error,p.error
            r=E.Run(p,n,12345)
            rows.append(dict(token=token,name=x["Name"],targets=x["Targets"],lua=r.dps,go=x["DPS"],n=n,wowN=x["N"],revision=x["Revision"],
                actions={k:[a.casts,a.dps] for k,a in sorted(r.abilities.items())},
                reference={k:v for k,v in sorted(x["Actions"].items()) if v[1]>0}))
    return rows

def rogue(n):
    data=json.loads(Path("tests/reference_multi.json").read_text(encoding="utf-8"))
    builds=json.loads(Path("tests/builds.json").read_text(encoding="utf-8"))
    index={b["Name"]:i+1 for i,b in enumerate(builds)}
    l=check.runtime();g=l.globals();M=g.RogueSimProfiles
    rows=[]
    for x in data:
        b=M.preset(index[x["Name"]],True)
        target=dict(M.copy(M.target).items())
        if x["Targets"]>1:target["count"]=x["Targets"]
        p=M.build(b,l.table_from(dict(duration=180,durationVariation=5,target=l.table_from(target))))
        assert not p.error,p.error
        r=g.RogueSimEngine.Run(p,n,12345)
        rows.append(dict(token="ROGUE",name=x["Name"],targets=x["Targets"],lua=r.dps,go=x["Dps"],n=n,wowN=x["N"],
            actions={k:[a.casts or 0,a.dps] for k,a in sorted(r.abilities.items())},
            reference={k:v for k,v in sorted(x["Actions"].items()) if v[1]>0}))
    return rows

def report(rows):
    base={(r["token"],r["name"]):r for r in rows if r["targets"]==1}
    for r in rows:
        one=base[r["token"],r["name"]]
        r["error"]=100*(r["lua"]/r["go"]-1)
        r["gain"]=r["lua"]-one["lua"];r["refGain"]=r["go"]-one["go"]
        print(f'{r["token"]:8s}{r["name"]:28s} x{r["targets"]}  {r["lua"]:7.1f} vs {r["go"]:7.1f} {r["error"]:+5.1f}%   gain {r["gain"]:+7.1f} vs {r["refGain"]:+7.1f}')
    for token in ("ROGUE","HUNTER","PALADIN"):
        sel=[r for r in rows if r["token"]==token and r["targets"]>1]
        if sel:print(token,len(sel),"mean abs error %.2f%% max %.2f%%"%(statistics.mean(abs(r["error"]) for r in sel),max(abs(r["error"]) for r in sel)),
                     "mean abs gain error %.1f DPS"%statistics.mean(abs(r["gain"]-r["refGain"]) for r in sel))
    return rows

if __name__=="__main__":
    n=int(os.getenv("RS_SAMPLES",1000 if "--save" in sys.argv else 200))
    rows=[]
    if "--mana" not in sys.argv:rows+=rogue(n)
    if "--rogue" not in sys.argv:rows+=mana(n)
    report(rows)
    detail=os.getenv("RS_DETAILS")
    if detail:
        for r in rows:
            if r["targets"]>1 and detail in (r["name"],"all"):
                print(r["token"],r["name"],r["targets"])
                print("  lua",{k:[round(v[0],1),round(v[1],1)] for k,v in r["actions"].items()})
                print("  ref",{k:[round(v[0],1),round(v[1],1)] for k,v in r["reference"].items()})
    if "--save" in sys.argv:
        assert n==1000 and all(r["wowN"]==1000 for r in rows) and len(rows)==63
        Path("tests/multi_results.json").write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding="utf-8")
