"""Several identical targets: Lua model vs WoWSims Forever, from tests/multi_refs.json, tests/warrior_multi_refs.json and
tests/reference_multi.json."""
import argparse,json,os,statistics
from pathlib import Path
import casters,modules
import check

def mana(n,profile=None):
    shared,own=[json.loads(Path("tests/%s_refs.json"%name).read_text(encoding="utf-8")) for name in ("multi","warrior_multi")]
    rows=[]
    for token in ("HUNTER","PALADIN","WARRIOR"):
        vm=modules.load(token)
        g=vm.globals()
        M,E=g.DeltaSimProfiles,g.DeltaSimEngine
        presets={(b.style,b.tier):i for i,b in g.DeltaSimClasses.active.builds.items()}
        for x in own if token=="WARRIOR" else shared:
            if profile is not None and x["Name"]!=profile:continue
            if token!="WARRIOR" and bool(x["Pet"])!=(token=="HUNTER"):continue
            b=M.preset(presets[x["Name"],"pre"],True,"Human")
            target=dict(M.copy(M.target).items())
            if x["Targets"]>1:target["count"]=x["Targets"]
            p=M.build(b,vm.table_from(dict(duration=x["Duration"],durationVariation=0,target=vm.table_from(target))))
            assert not p.error,p.error
            r=E.Run(p,n,check.luck(x["Name"]))
            rows.append(dict(token=token,name=x["Name"],targets=x["Targets"],lua=r.dps,go=x["DPS"],n=n,wowN=x["N"],revision=x["Revision"],
                actions={k:[a.casts,a.dps] for k,a in sorted(r.abilities.items())},
                reference={k:v for k,v in sorted(x["Actions"].items()) if v[1]>0}))
    return rows

def rogue(n,profile=None):
    data=json.loads(Path("tests/reference_multi.json").read_text(encoding="utf-8"))
    builds=json.loads(Path("tests/builds.json").read_text(encoding="utf-8"))
    index={b["Name"]:i+1 for i,b in enumerate(builds)}
    l=check.runtime();g=l.globals();M=g.DeltaSimProfiles
    rows=[]
    for x in data:
        if profile is not None and x["Name"]!=profile:continue
        b=M.preset(index[x["Name"]],True)
        target=dict(M.copy(M.target).items())
        if x["Targets"]>1:target["count"]=x["Targets"]
        p=M.build(b,l.table_from(dict(duration=180,durationVariation=5,target=l.table_from(target))))
        assert not p.error,p.error
        r=g.DeltaSimEngine.Run(p,n,check.luck(x["Name"]))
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
    for token in ("ROGUE","HUNTER","PALADIN","WARRIOR"):
        sel=[r for r in rows if r["token"]==token and r["targets"]>1]
        if sel:print(token,len(sel),"mean abs error %.2f%% max %.2f%%"%(statistics.mean(abs(r["error"]) for r in sel),max(abs(r["error"]) for r in sel)),
                     "mean abs gain error %.1f DPS"%statistics.mean(abs(r["gain"]-r["refGain"]) for r in sel))
    return rows

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument("--mana",action="store_true",help="Hunter, Paladin and Warrior only")
    group.add_argument("--rogue",action="store_true",help="Rogue only")
    group.add_argument("--casters",action="store_true",help="Only the classes that fight with spells (casters.py)")
    parser.add_argument("--profile",help="Replay just one build, e.g. sv_melee, including its single-target control")
    parser.add_argument("--samples",type=int,default=os.getenv("RS_SAMPLES"),help="Lua fights per case")
    parser.add_argument("--details",action="store_true",help="Print action counts and DPS")
    parser.add_argument("--save",action="store_true",help="Update the full 81-case report")
    args=parser.parse_args()
    n=args.samples if args.samples is not None else (1000 if args.save else 200)
    if n<1:parser.error("--samples must be positive")
    if args.save and (args.profile is not None or args.mana or args.rogue or n!=1000):
        parser.error("--save requires all profiles at 1000 samples")
    if args.casters:casters.compare("multi",n,args.profile,args.save);parser.exit()
    rows=[]
    if not args.mana:rows+=rogue(n,args.profile)
    if not args.rogue:rows+=mana(n,args.profile)
    if not rows:parser.error("No cases for this profile and class selection")
    report(rows)
    detail="all" if args.details else os.getenv("RS_DETAILS")
    if detail:
        for r in rows:
            if r["targets"]>1 and detail in (r["name"],"all"):
                print(r["token"],r["name"],r["targets"])
                print("  lua",{k:[round(v[0],1),round(v[1],1)] for k,v in r["actions"].items()})
                print("  ref",{k:[round(v[0],1),round(v[1],1)] for k,v in r["reference"].items()})
    if args.save:
        assert n==1000 and all(r["wowN"]==(5000 if r["token"]=="WARRIOR" else 1000) for r in rows) and len(rows)==81
        Path("tests/multi_results.json").write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding="utf-8")
    if not args.mana and not args.rogue and args.profile is None:casters.compare("multi",n,None,args.save)
