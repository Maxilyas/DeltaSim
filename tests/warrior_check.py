"""The Warrior against WoWSims Forever beyond the usual cases: how he plays, his race, what he drinks, every kind of weapon
and effect he can wear, each talent taken away or added. tests/combat_check.py, multi_check.py and varied_check.py hold the
usual ones, tests/warrior.py his rules one by one.

    python tests/warrior_check.py                        every case, 300 fights each
    python tests/warrior_check.py wear 1500              every piece with an effect, one at a time (tools/warrior_wear.py)
    python tests/warrior_check.py talents 2000           one file, more fights
    python tests/warrior_check.py refs 2000 --only=arms --case="bis raid 45" --detail
                                                         one case, technique by technique, while a rule is being worked on
    python tests/warrior_check.py --strict               fails above 0.5 % on average, 2 % at worst, or on a wrong sign"""
import json,re,statistics,sys
from pathlib import Path
from check import luck
import warrior
FILES=("habits","pieces","talents","wear")
# The habits of the player, by the name of the group that the reference shows or hides.
HABITS={"Overpower Weaving":("overpower",False),"Rend Weave ON/OFF":("rend",False),"Hamstring Weave ON/OFF":("hamstring",False),"Stance Dance ON/OFF":("dance",False),
 "Recklessness ON/OFF":("recklessness",True),"Sunder Armor":("sunder","none"),"Sunder Armor: Refresh":("sunder","keep")}
# What the reference calls each technique.
NAMES={"other_id:OtherActionAttack tag:14":"Main Hand","other_id:OtherActionAttack tag:15":"Off Hand","10610":"Windfury Totem","20662":"Execute","23894":"Bloodthirst","21553":"Mortal Strike","11567":"Heroic Strike",
 "1680/14":"Whirlwind","1680/15":"Whirlwind","11585":"Overpower","412609":"Deep Wounds","11574":"Rend","1310222":"Spearing Strike","7373":"Hamstring","11605":"Slam","20569":"Cleave","12723":"Sweeping Strikes",
 "12723/1":"Sweeping Strikes","27655":"Flame Lash","11597":"Sunder Armor","12328":"Death Wish","1719":"Recklessness","18499":"Berserker Rage","1329555":"Reckless Swings","2687":"Bloodrage","2457":"Battle Stance",
 "2458":"Berserker Stance","11551":"Battle Shout","other_id:OtherActionAttack tag:18797":"Extra Attack: Flurry Axe","other_id:OtherActionAttack tag:15601":"Extra Attack: Hand of Justice",
 "other_id:OtherActionAttack tag:1290261":"Extra Attack: Weaponmaster","15851":"Dragonbreath Chili",
 # Effects of the pieces in the cases.
 "other_id:OtherActionAttack tag:21919":"Extra Attack: Thrash","1305394":"Fatal Wound","18107":"Wound","18138":"Shadow Bolt","1305398":"Shadow Bolt","1306622":"Rotcleaver","1306684":"Rumination",
 "21992/1":"Thunderfury","18203":"Poison","1299739":"Bloodmail","21162":"Fireball","18796":"Fireball","1319378":"Waxing Moon","1292738":"Strike of the Hydra","1292739":"Strike of the Hydra","1292657":"Strike of the Hydra"}
def profile(vm,x,variation=0):
    """The fight of a reference case: his sheet, his habits, his target."""
    b=warrior.dressed(vm,x);b.options.sunder=None
    for group in x.get("Habits") or ():
        key,value=HABITS[group];b.options[key]=value
    target=dict(level=63,armor=3731,sunder=True,curseOfElements=True,curseOfRecklessness=True,giftOfArthas=True)
    if x["GearName"].startswith("sunder") or x["GearName"] in ("expose","improvedSunderArmor"):target["sunder"]=False
    if x["GearName"]=="expose":target["exposeArmor"]=True
    if x["GearName"] in ("dragonkin","humanoid"):target["mob"]=3 if x["GearName"]=="dragonkin" else 6
    if x["Targets"]>1:target["count"]=x["Targets"]
    p=vm.globals().DeltaSimProfiles.build(b,vm.table_from(dict(duration=x["Duration"],durationVariation=variation,target=vm.table_from(target))))
    assert not p.error,(x["GearName"],p.error)
    return p
def techniques(r,x):
    """Casts and damage a second, the engine beside the reference."""
    want={}
    for k,(casts,dps) in x["Actions"].items():
        q=want.setdefault(NAMES.get(k,k),[0,0]);q[0]+=casts;q[1]+=dps
    have={k:(a.casts,a.dps) for k,a in r.abilities.items()}
    for k in sorted(set(want)|set(have),key=lambda k:-max(want.get(k,(0,0))[1],have.get(k,(0,0))[1])):
        a,q=have.get(k,(0,0)),want.get(k,(0,0))
        if max(a[0],q[0],a[1],q[1])>.05:print("    %-34s casts %7.2f vs %7.2f   dps %7.2f vs %7.2f  %+6.2f"%(k,a[0],q[0],a[1],q[1],a[1]-q[1]))
def compare(name,n,only=None,case="",detail=False):
    """Every case of a file: the gap, and what the change brings beside what it brings in the reference."""
    vm=warrior.load();E=vm.globals().DeltaSimEngine;rows,base=[],{}
    for x in json.loads(Path("tests/warrior%s_refs.json"%("_"+name if name!="refs" else "")).read_text(encoding="utf-8")):
        label="%s %s %s %d x%d"%(x["Name"],x["GearName"],"raid" if x["Buffed"] else "solo",x["Duration"],x["Targets"])
        if only and x["Name"] not in only.split(",") or not all(w in label.split() for w in case.split()):continue
        r=E.Run(profile(vm,x,5 if name=="varied" else 0),n,luck(x["Name"],x["Duration"],x["Buffed"],x["Targets"]))
        row=dict(label=label,lua=r.dps,go=x["DPS"],error=100*(r.dps/x["DPS"]-1));note=""
        if x["GearName"]=="pre" and x["Buffed"] and x["Duration"]==180 and x["Targets"]==1:base[x["Name"]]=row
        elif x["Name"] in base and x["Buffed"] and x["Duration"]==180 and x["GearName"]!="bis":
            row.update(delta=r.dps-base[x["Name"]]["lua"],reference=x["DPS"]-base[x["Name"]]["go"]);note="   gain %+7.1f vs %+7.1f"%(row["delta"],row["reference"])
        print("%-48s %7.1f vs %7.1f %+6.2f%%%s"%(label,r.dps,x["DPS"],row["error"],note),flush=True)
        if detail:techniques(r,x)
        rows.append(row)
    if rows:
        e=[abs(r["error"]) for r in rows];d=[abs(r["delta"]-r["reference"]) for r in rows if "delta" in r]
        wrong=[r["label"] for r in rows if "delta" in r and abs(r["reference"])>=5 and r["delta"]*r["reference"]<=0]
        print("%s: %d cases, mean gap %.2f %%, max %.2f %%%s%s"%(name,len(rows),statistics.mean(e),max(e),", a gain is %.1f DPS away"%statistics.mean(d) if d else "",", wrong signs: "+", ".join(wrong) if wrong else ""))
        if "--strict" in sys.argv:assert statistics.mean(e)<.5 and max(e)<2 and not wrong,(name,wrong)
    return rows
def wear(n,only=None):
    """Each piece in the place of the reference's: the whole fight, and what its own effects deal."""
    vm=warrior.load();E=vm.globals().DeltaSimEngine;base,plain={},{}
    for x in json.loads(Path("tests/warrior_refs.json").read_text(encoding="utf-8")):
        if x["GearName"]=="pre" and x["Buffed"] and x["Duration"]==180:base[x["Name"]]=x
    rows=[]
    for q in json.loads(Path("tests/warrior_wear_refs.json").read_text(encoding="utf-8")):
        if only and str(q["Id"]) not in only.split(","):continue
        x=json.loads(json.dumps(base[q["Name"]]));x["GearName"]="wear"
        if q["Name"] not in plain:plain[q["Name"]]=E.Run(profile(vm,x),max(n,3000),luck(q["Name"],180,True,1))
        x["Gear"]["items"][list(vm.globals().DeltaSimProfiles.slots.values()).index(q["Slot"])]["id"]=q["Id"]
        r=E.Run(profile(vm,x),n,luck(q["Name"],180,True,1))
        own=sum(a.dps for k,a in r.abilities.items() if not plain[q["Name"]].abilities[k])
        row=dict(id=q["Id"],error=100*(r.dps/q["DPS"]-1),delta=r.dps-plain[q["Name"]].dps,reference=q["DPS"]-base[q["Name"]]["DPS"],own=own,wanted=q["Own"]);rows.append(row)
        name=vm.globals().DeltaSimCatalog["items"][q["Id"]].name
        print("%6d %-36s %-7s %7.1f vs %7.1f %+6.2f%%   gain %+7.1f vs %+7.1f   its effects %6.2f vs %6.2f"%(q["Id"],name[:36],q["Name"],r.dps,q["DPS"],row["error"],row["delta"],row["reference"],own,q["Own"]),flush=True)
    e=[abs(r["error"]) for r in rows];d=[abs(r["delta"]-r["reference"]) for r in rows];o=[abs(r["own"]-r["wanted"]) for r in rows if r["wanted"]]
    wrong=[r["id"] for r in rows if abs(r["reference"])>=5 and r["delta"]*r["reference"]<=0]
    print("wear: %d pieces, mean gap %.2f %%, max %.2f %%, a gain is %.1f DPS away, their effects %.2f DPS%s"%(len(rows),statistics.mean(e),max(e),statistics.mean(d),statistics.mean(o) if o else 0,", wrong signs: %s"%wrong if wrong else ""))
    if "--strict" in sys.argv:assert statistics.mean(e)<.5 and max(e)<2 and not wrong,wrong
if __name__=="__main__":
    options=dict(re.fullmatch(r"--(\w+)=(.*)",a).groups() for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    words=[a for a in sys.argv[1:] if not a.startswith("--")]
    count=next((int(a) for a in words if a.isdigit()),300)
    for name in [a for a in words if not a.isdigit()] or FILES:wear(count,options.get("only")) if name=="wear" else compare(name,count,options.get("only"),options.get("case",""),"--detail" in sys.argv)
