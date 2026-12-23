"""The Rogue against WoWSims Forever, every piece with an effect one at a time: weapons in each hand, trinkets, armor, sets,
enchants and oils, for three ways to play (tools/rogue_bench.go, tools/rogue_wear.py). tests/check.py holds his usual cases.

    python tests/rogue_check.py                       every change, 300 fights each
    python tests/rogue_check.py 3000                  more fights
    python tests/rogue_check.py --only=hemo --id=17075,s184,e803,o3824
                                                      one way to play, some pieces, sets, enchants or oils
    python tests/rogue_check.py --detail ...          source by source, when .ref/rogue still holds the fights
    python tests/rogue_check.py --strict              fails above 0.5 % on average, 2 % at worst, on a wrong sign or a wrong sheet"""
import json,re,statistics,sys
from pathlib import Path
import modules
from check import luck
# What the reference calls each source.
NAMES={"other_id:OtherActionAttack tag:14":"Main Hand","other_id:OtherActionAttack tag:15":"Off Hand","10610":"Windfury Totem","16511":"Hemorrhage","11290":"Garrote","11354":"Deadly Poison","11337":"Instant Poison",
 "14278":"Ghostly Strike","27655":"Flame Lash","15851":"Dragonbreath Chili","other_id:OtherActionAttack tag:15601":"Extra Attack: Hand of Justice"}
# The outfit of each way to play: the preset of the reference, then what tools/rogue_bench.go changes in it.
STYLES={"combat":(3,{}),"mutilate":(1,{}),"hemo":(7,dict(talents="005302011-320003-005220231301221151",gear={16:13361,17:12535},ench={16:1900,17:803}))}
PLACES=(1,2,3,15,5,9,10,6,7,8,11,12,13,14,16,17,18)   # the places of the game, in the order of the reference
KEYS=("strength","agility","ap","hit","spellHit","crit","spellCrit","expertise","armorPen","flatPhysicalDamage","hasteMult")
def profile(vm,x):
    """The fight of a change, and its sheet when it differs from the reference's."""
    g=vm.globals();M=g.DeltaSimProfiles
    index,more=STYLES[x["Build"]];b=M.preset(index,True)
    if "talents" in more:b.talents=g.DeltaSimCharacter.ParseTalentString(more["talents"])
    for part in ("gear","ench"):
        for slot,id in more.get(part,{}).items():b[part][slot]=id
    for key,part in dict(Wear="gear",Enchant="ench",Stone="stones").items():
        for slot,id in x.get(key,{}).items():b[part][PLACES[int(slot)]]=id
    target=vm.table_from(dict(level=63,armor=3731,sunder=True,curseOfElements=True,curseOfRecklessness=True,giftOfArthas=True,mob=x.get("Mob"),family=x.get("Family")))
    p=M.build(b,vm.table_from(dict(duration=180,durationVariation=0,target=target)))
    assert not p.error,(x,p.error)
    wrong={}
    for key,want in zip(KEYS,x["Stats"]):
        have=p[key]
        if key=="crit" and p.mh.type in ("Dagger","Fist"):have+=p.talents.HackAndSlash or 0
        # The sheet of the reference leaves out the attack power against one kind of creature.
        if key=="ap" and x.get("Mob"):continue
        if abs(have-want)>1e-5:wrong[key]=(round(have,4),round(want,4))
    return p,wrong
def label(vm,x):
    db=vm.globals().DeltaSimCatalog;E=vm.globals().DeltaSimItems
    if "Set" in x:return "s%d"%x["Set"][0],"%s (%d)"%(db.setNames[x["Set"][0]],x["Set"][1])
    if "Wear" in x:
        slot,id=next(iter(x["Wear"].items()));return str(id),db["items"][id].name+{"14":" (MH)","15":" (OH)"}.get(slot,"")
    if "Enchant" in x:
        slot,id=next(iter(x["Enchant"].items()));return "e%d"%id,E.enchants[id].name.replace("Enchant Weapon - ","").replace("Enchant: ","")+(" (MH)" if slot=="14" else " (OH)")
    if "Stone" in x:
        slot,id=next(iter(x["Stone"].items()));return "o%d"%id,db.consumes[id].name+(" (MH)" if slot=="14" else " (OH)")
    return "","the outfit"
def fights(x):
    """All that the reference counted for a change, while .ref/rogue holds it (tools/rogue_wear.py)."""
    name=x["Build"];hand=lambda slot:{"14":16,"15":17}[slot]
    if "Set" in x:name+="-set%d.%d"%tuple(x["Set"])
    elif "Wear" in x:
        slot,id=next(iter(x["Wear"].items()));name+="-%d.%d"%(PLACES[int(slot)],id)
    elif "Enchant" in x:
        slot,id=next(iter(x["Enchant"].items()));name+="-%de%d"%(PLACES[int(slot)],id)
    elif "Stone" in x:
        slot,id=next(iter(x["Stone"].items()));name+="-%do%d"%(PLACES[int(slot)],id)
    f=Path(".ref/rogue/%s.%d.json"%(name,x["N"]))
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None
def sources(r,x):
    """Casts, hits, criticals, misses, dodges and ticks a fight, then damage a second, beside the reference."""
    q=fights(x)
    if not q:return
    want={}
    for k,v in q["Actions"].items():
        w=want.setdefault(NAMES.get(k,k),[0]*8)
        for i,n in enumerate(v):w[i]+=n
    have={k:[a.dps]+[a[f] or 0 for f in ("casts","hits","crits","glance","miss","dodge","ticks")] for k,a in r.abilities.items()}
    for k in sorted(set(want)|set(have),key=lambda k:-max(want.get(k,[0])[0],have.get(k,[0])[0])):
        for who,v in (("ours",have.get(k)),("ref",want.get(k))):
            if v and max(v)>.02:print("    %-34s %-4s dps %7.2f   casts %6.2f hits %6.2f crits %6.2f glances %6.2f miss %5.2f dodge %5.2f ticks %6.2f"%(k,who,*v))
def compare(n,only=None,ids=None,detail=False,cases=None):
    vm=modules.load("ROGUE");E=vm.globals().DeltaSimEngine;base,rows={},[]
    for x in cases or json.loads(Path("tests/rogue_wear_refs.json").read_text(encoding="utf-8")):
        if only and x["Build"] not in only.split(","):continue
        key,name=label(vm,x)
        if key and ids and key not in ids.split(","):continue
        p,wrong=profile(vm,x);r=E.Run(p,n if key else max(n,3000),luck(x["Build"],180,True,1))
        if not key:base[x["Build"]]=(r,x)
        plain,ref=base[x["Build"]]
        own=sum(a.dps for k,a in r.abilities.items() if not plain.abilities[k])
        row=dict(build=x["Build"],key=key,name=name,lua=r.dps,go=x["DPS"],error=100*(r.dps/x["DPS"]-1),delta=r.dps-plain.dps,reference=x["DPS"]-ref["DPS"],own=own,wanted=x["Own"],sheet=wrong);rows.append(row)
        print("%-8s %-7s %-42s %7.1f vs %7.1f %+6.2f%%   gain %+7.1f vs %+7.1f   its effects %6.2f vs %6.2f%s"%(x["Build"],key,name[:42],r.dps,x["DPS"],row["error"],row["delta"],row["reference"],own,x["Own"],"   SHEET %s"%wrong if wrong else ""),flush=True)
        if detail:sources(r,x)
    e=[abs(r["error"]) for r in rows];d=[abs(r["delta"]-r["reference"]) for r in rows if r["key"]];o=[abs(r["own"]-r["wanted"]) for r in rows if r["wanted"]]
    wrong=[r["name"] for r in rows if abs(r["reference"])>=5 and r["delta"]*r["reference"]<=0];sheets=[r["name"] for r in rows if r["sheet"]]
    print("%d changes, mean gap %.2f %%, max %.2f %%, a gain is %.1f DPS away, their effects %.2f DPS%s%s"%(len(rows),statistics.mean(e),max(e),statistics.mean(d or [0]),statistics.mean(o or [0]),", wrong signs: %s"%wrong if wrong else "",", wrong sheets: %s"%sheets if sheets else ""))
    if "--strict" in sys.argv:assert statistics.mean(e)<.5 and max(e)<2 and not wrong and not sheets,(wrong,sheets)
    return rows
if __name__=="__main__":
    options=dict(re.fullmatch(r"--(\w+)=(.*)",a).groups() for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    compare(next((int(a) for a in sys.argv[1:] if a.isdigit()),300),options.get("only"),options.get("id"),"--detail" in sys.argv)
