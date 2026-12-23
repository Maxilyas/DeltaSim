"""Event simulation vs independent WoWSims Forever trial means, from tests/combat_refs.json and tests/warrior_refs.json.

RS_SAMPLES sets the number of fights per case, RS_DETAILS=1 or all prints the techniques, and
RS_ONLY=sv_weave keeps one build while a rotation is being worked on (never with --save).
--mana: Hunter and Paladin only. --casters: only the classes that fight with spells, from their own files (casters.py)."""
import json,os,statistics,sys
from pathlib import Path
import casters,modules
from check import luck

TOKENS=("HUNTER","PALADIN","WARRIOR")
def compare(n=200,verbose=False):
    # Hunter and Paladin share a file, the Warrior has his own (tools/warrior_bench.go).
    shared,own=[json.loads(Path("tests/%s_refs.json"%name).read_text(encoding="utf-8")) for name in ("combat","warrior")]
    only=os.getenv("RS_ONLY")
    assert not (only and "--save" in sys.argv)
    results=[]; baseline={}; report=[]
    for token in TOKENS:
        vm=modules.load(token)
        g=vm.globals()
        M,E=g.DeltaSimProfiles,g.DeltaSimEngine
        presets={(b.style,b.tier):i for i,b in g.DeltaSimClasses.active.builds.items()}
        for x in own if token=="WARRIOR" else shared:
            if token!="WARRIOR" and bool(x["Pet"])!=(token=="HUNTER"):continue
            if only and x["Name"]!=only:continue
            tier=x["GearName"]
            variant=tier not in ("pre","bis")
            i=presets[x["Name"],"pre" if variant else tier]
            b=M.preset(i,x["Buffed"],"Human")
            if variant:
                for slot,v in zip(M.slots.values(),x["Gear"]["items"]):
                    b.gear[slot]=v.get("id")
                    b.ench[slot]=v.get("enchant")
            p=M.build(b,vm.table_from(dict(duration=x["Duration"],durationVariation=0)))
            assert not p.error,p.error
            # The Warrior's thirteen numbers are in tests/warrior.py, for every case.
            for z,fields in [] if token=="WARRIOR" else [('Stats',dict(strength=0,agility=1,intellect=3,spirit=13,ap=14,rap=15,sp=5,mana=30,mp5=31)),('Pseudo',dict(hit=12,spellHit=13,crit=14,spellCrit=15,rangedCrit=25,expertise=27))]:
                for k,pos in fields.items():
                    assert abs(p[k]-x[z][pos])<.001,(x['Name'],k,p[k],x[z][pos])
            r=E.Run(p,n,luck(x["Name"],x["Duration"],x["Buffed"]))
            error=100*(r.dps/x['DPS']-1)
            label=f"{x['Name']} {x['GearName']} {x['Duration']}s {'raid' if x['Buffed'] else 'solo'}"
            print(f"{label:30s} {r.dps:6.1f} vs {x['DPS']:6.1f} {error:+5.1f}%")
            if verbose and (x["Duration"]==180 and x["Buffed"] and x["GearName"]=='pre' or verbose=='all'):
                print(' '.join(f'{k}={a.casts:.1f}/{a.dps:.1f}' for k,a in sorted(r.abilities.items())))
            row=dict(name=x['Name'],gear=tier,buffed=x['Buffed'],duration=x['Duration'],lua=r.dps,go=x['DPS'],error=error,token=token,
                     n=n,wowN=x['N'],revision=x["Revision"])
            row["actions"]={k:[a.casts,a.dps] for k,a in sorted(r.abilities.items())}
            if variant:
                base=baseline[x["Name"]]
                row.update(delta=r.dps-base["lua"],reference=x["DPS"]-base["go"])
            elif tier=="pre" and x["Buffed"] and x["Duration"]==180:baseline[x["Name"]]=row
            report.append(row)
            results.append((label,r.dps,x['DPS'],error,token))
    errors=[abs(a[3]) for a in results]
    print(f'Mean absolute error {statistics.mean(errors):.2f}%  max {max(errors):.2f}%')
    assert only or len(results)==94
    for tok in TOKENS:
        selected=[a for a in report if a["token"]==tok]
        if not selected:continue
        ee=[abs(a["error"]) for a in selected]
        de=[a for a in selected if "delta" in a]
        print(tok,len(ee),round(statistics.mean(ee),2),round(max(ee),2),"delta error",round(statistics.mean(abs(a['delta']-a['reference']) for a in de),2))
        for a in de:print(a["name"],a["gear"],round(a["delta"],1),round(a["reference"],1))
    if "--save" in sys.argv:
        assert all(abs(a["error"])<7 for a in report) and statistics.mean(errors)<3
        assert len([a for a in report if "delta" in a])==40
        assert all(a["delta"]*a["reference"]>0 for a in report if "delta" in a and abs(a["reference"])>=5)
        assert n==1000 and all(x['N']==1000 for x in shared) and all(x['N']==5000 for x in own)
        Path('tests/combat_results.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return results

if __name__=="__main__":
    n=int(os.getenv("RS_SAMPLES",1000 if "--save" in sys.argv else 200))
    if "--casters" not in sys.argv:compare(n,os.getenv("RS_DETAILS"))
    # One target, then the worth of each change of gear, of talents and of habits.
    if "--mana" not in sys.argv:
        for kind in ("","gear","ways"):casters.compare(kind,n,os.getenv("RS_ONLY"),"--save" in sys.argv)
