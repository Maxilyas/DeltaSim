"""Every piece with an effect that a Hunter or a Paladin can wear, against WoWSims Forever: tests/class_wear_refs.json,
written by tools/class_wear.py. tests/combat_check.py holds the usual fights.

    python tests/class_check.py [HUNTER] [PALADIN] [300]    a line for each piece that is far, then the averages
    python tests/class_check.py --all                       a line for each piece
    python tests/class_check.py --only=mm,sv_melee          some builds alone
    python tests/class_check.py --strict                    fails above 0.5 % on average, 2 % at worst, or on a wrong sign"""
import json,statistics,sys
from pathlib import Path
import modules
# The first number is a whole fight, the second what the effects of the piece deal by themselves.
WORST,MEAN,SIGN=2,.5,5
def main(words,options):
    n=next((int(a) for a in words if a.isdigit()),300);names=[a for a in words if not a.isdigit()] or ["HUNTER","PALADIN"]
    refs=json.loads(Path(options.get("refs") or "tests/class_wear_refs.json").read_text(encoding="utf-8"))
    shared={x["Name"]:x for x in json.loads(Path("tests/combat_refs.json").read_text(encoding="utf-8")) if x["GearName"]=="pre" and x["Buffed"] and x["Duration"]==180}
    bad=[]
    for token in names:
        vm=modules.load(token);g=vm.globals();M,E=g.DeltaSimProfiles,g.DeltaSimEngine
        builds={b.style:i for i,b in g.DeltaSimClasses.active.builds.items() if b.tier=="pre"}
        def fight(name,slot=None,piece=None):
            b=M.preset(builds[name],True,"Human")
            if slot:b.gear[slot]=piece
            p=M.build(b,vm.table_from(dict(duration=180,durationVariation=0)));assert not p.error,(name,piece,p.error)
            r=E.Run(p,n,4321);return r.dps,{k:a.dps for k,a in r.abilities.items()}
        base,rows={},[]
        for q in refs:
            if q["Token"]!=token or options.get("only") and q["Name"] not in options["only"].split(","):continue
            name=q["Name"]
            if name not in base:base[name]=fight(name)
            dps,parts=fight(name,q["Slot"],q["Id"])
            own=sum(v for k,v in parts.items() if k not in base[name][1])
            error=100*(dps/q["DPS"]-1);gain,want=dps-base[name][0],q["DPS"]-shared[name]["DPS"]
            wrong=abs(want)>SIGN and gain*want<0
            rows.append((abs(error),abs(gain-want),own-q["Own"] if q["Own"]>.05 or own>.05 else None))
            if options.get("all") or abs(error)>1 or wrong or abs(own-q["Own"])>max(.6,.08*q["Own"]):
                label=g.DeltaSimCatalog["items"][q["Id"]].name
                print("%-8s %-14s %-6d %-32s %7.1f vs %7.1f %+5.2f%%  gain %+6.1f vs %+6.1f  effects %5.2f vs %5.2f%s"%(token,name,q["Id"],label[:32],dps,q["DPS"],error,gain,want,own,q["Own"],"  WRONG SIGN" if wrong else ""))
            if abs(error)>WORST or wrong:bad.append((name,q["Id"],round(error,2),round(gain,1),round(want,1)))
        if not rows:continue
        effects=[abs(r[2]) for r in rows if r[2] is not None];mean=statistics.mean(r[0] for r in rows)
        if mean>MEAN:bad.append((token,"mean",round(mean,2)))
        print("%s: %d pieces, mean gap %.2f %%, max %.2f %%, a gain is %.1f DPS away, their effects %.2f DPS"%(token,len(rows),mean,max(r[0] for r in rows),statistics.mean(r[1] for r in rows),statistics.mean(effects) if effects else 0))
    if "strict" in options:assert not bad,bad
if __name__=="__main__":
    given=sys.argv[1:]
    main([a for a in given if not a.startswith("--")],{a[2:].split("=")[0]:a.split("=",1)[1] if "=" in a else True for a in given if a.startswith("--")})
