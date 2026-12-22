"""Fourteen effects of pieces, one by one. Check damage by source and active cooldowns before comparing total DPS."""
import argparse,json
from pathlib import Path
from check import runtime
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument("--without",action="store_true",help="also measure the same gear without this effect")
args=cli.parse_args()
g=runtime().globals()
M,I,E=g.DeltaSimProfiles,g.DeltaSimItems,g.DeltaSimEngine
n=1000
slots={6:10,12:13,14:16,15:17}
cases=json.loads(Path("tests/reference_c3.json").read_text(encoding="utf-8"))
assert len({x["Name"] for x in cases})==len(cases)==14
for x in cases:
    assert x["N"]==n
    i,slot,family=map(int,x["Name"].split("/"))
    b=M.preset(3,True)
    assert M.equip(b,slots[slot],i) is True,(i,slot)
    p=M.build(b)
    p.durationVariation=0
    p.target.mob=0
    p.target.family=family or None
    item=I['items'][i]
    a=E.Run(p,n,12345)
    if args.without:
        # Keep the item, permanent stats and enchant. Only remove the special effect.
        try:
            I['items'][i]=None
            base=E.Run(p,n,12345)
        finally:
            I['items'][i]=item
        print("Effect on total DPS",x["Name"],round(a.dps-base.dps,2),flush=True)
    value=a.abilities[item.name]
    source=value.dps if value else 0
    sid=item.procs[1].spell if item.procs else 1295633 if i==274760 else 0
    ref=x["Actions"].get(str(sid),[0,0])[1]
    if i in (274760,19950,22678):
        assert value.casts==x["Actions"]["item_id:"+str(i)][0]>0,(i,value.casts)
    if i in (9419,274647,19950,22678) or (i==10760 and not family):
        assert source==ref==0,x["Name"]
    else:
        assert ref>0 and source>0 and abs(source-ref)<=max(.25,.04*ref),(x["Name"],source,ref)
    assert abs(a.dps/x["Dps"]-1)<.02,(x["Name"],a.dps,x["Dps"])
    print(x["Name"],item.name,"proc",round(source,3),round(ref,3),"total",round(a.dps,2),round(x["Dps"],2),flush=True)
