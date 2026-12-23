"""The cat Druid against WoWSims Forever (tools/cat_bench.go): the statistics of every case, equal to the last digit, then the
fights. tests/cat.py holds his rules one by one.

    python tests/cat_check.py                          every file, 300 fights each
    python tests/cat_check.py sheets                   the statistics alone
    python tests/cat_check.py wear 1000                every piece with an effect, one at a time (tools/cat_wear.py)
    python tests/cat_check.py refs 2000 --only=cat --case="page raid 180" --detail
                                                       one case, source by source, while a rule is being worked on
    python tests/cat_check.py --strict                 fails above the limits written below
    python tests/cat_check.py --save 3000              writes tests/cat_results.json, cat_multi_results.json and cat_varied_results.json"""
import json,re,statistics,sys
from pathlib import Path
import modules
from check import luck
FILES=("refs","varied","multi","habits","talents")
RAID=("arcaneIntellect","prayerOfSpirit","markOfTheWild","powerWordFortitude","strengthOfEarthTotem","graceOfAirTotem","windfuryTotem","battleShout","greaterBlessingOfKings",
 "greaterBlessingOfMight","manaSpringTotem","judgementOfWisdom")
# What the reference's page picks, without the bomb that stuns: it never touches a boss.
FULL=(274274,250072,12662,12460,8412,10646,12451,21151,12217,13452,250329,250341,9088,247755,13454,6373,13444,13442)
SLOTS=(1,2,3,15,5,9,10,6,7,8,11,12,13,14,16,17,18)
NAMES={"other_id:OtherActionAttack tag:14":"Paw","10610":"Windfury Totem","9830":"Shred","9850":"Claw","9904":"Rake","9896":"Rip","22829":"Ferocious Bite","31018":"Ferocious Bite","9867":"Ravage",
 "1322605":"Shifting Power","768":"Cat Form","29166":"Innervate","9907":"Faerie Fire","item_id:10646":"Goblin Sapper Charge","15851":"Dragonbreath Chili","16387/1":"Flametongue Totem"}
VM=[]
def load():
    if not VM:VM.append(modules.load("DRUID.cat"))
    return VM[0]
def table(vm,d):return vm.table_from({k:table(vm,v) if isinstance(v,dict) else v for k,v in d.items()})
def cases(name):
    p=Path("tests/cat%s_refs.json"%("_"+name if name!="refs" else ""))
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
def sheet(vm,x):
    """The outfit of a reference case, as the addon keeps it."""
    items=x["Gear"]["items"]
    def field(k):return {s:i[k] for s,i in zip(SLOTS,items) if i.get("id") and i.get(k)}
    raid=x["State"]!="solo"
    b=dict(gear=field("id"),ench=field("enchant"),suffix=field("random_suffix"),race=x["Race"],level=60,buffs={k:True for k in RAID} if raid else {},consumes={},stones={},poisons={},options={},loose=True)
    vm.globals().code=x["Talents"]
    b["talents"]=dict(vm.eval("DeltaSimCharacter.ParseTalentString(code)").items())
    drinks=x.get("Consumables") or {}
    if x["State"]=="full":b["consumes"]={k:True for k in FULL if k!=12662 or drinks.get("conjured_id",k)==k}
    if drinks.get("conjured_id") not in (None,12662):b["consumes"][drinks["conjured_id"]]=True
    if drinks.get("mhImbue_id"):b["stones"]={16:drinks["mhImbue_id"]}
    target=dict(level=63,armor=3731,sunder=True,curseOfElements=True,curseOfRecklessness=True,giftOfArthas=True)
    for h in x.get("Habits") or ():
        if h=="flametongue":b["buffs"].pop("windfuryTotem",None);b["buffs"]["flametongueTotem"]=True
        elif h=="faerie":target.update(faerieFire=True,curseOfRecklessness=False)
        elif h=="openArmor":target["curseOfRecklessness"]=False
        elif h=="tea":b["consumes"].pop(12662,None);b["consumes"][7676]=True
        elif h=="darkRune":pass
        elif h in("front","cannotShred"):b["options"]["place"]="front" if h=="front" else "side"
        else:
            key={"-9907":"noFaerie","-9896":"noRip","-9904":"noRake","-1322605":"noShift","-29166":"noInnervate","22829>31018":"bookBite"}.get(h,h);b["options"][key]=True
    mob=re.search(r"mob:(\d)",x["GearName"]);foe={"beast":1,"elemental":4}.get(x["GearName"]) or mob and int(mob[1])
    if foe:target["mob"]=foe
    if x["Targets"]>1:target["count"]=x["Targets"]
    return b,target
def profile(vm,x,variation=0):
    b,target=sheet(vm,x)
    p=vm.globals().DeltaSimProfiles.build(table(vm,b),table(vm,dict(duration=x["Duration"],durationVariation=variation,target=target)))
    assert not p.error,(x["GearName"],p.error)
    return p
def label(x):return "%s %s %s %d x%d"%(x["Name"],x["GearName"],x["State"],x["Duration"],x["Targets"])
def sheets():
    """Every number of the character sheet, before any fight."""
    vm=load();n=0;seen=set()
    for name in FILES:
        for x in cases(name):
            one=json.dumps((x["Stats"],x["Pseudo"]))+x["GearName"]
            if one in seen:continue
            seen.add(one);p=profile(vm,x);s,q=x["Stats"],x["Pseudo"]
            # No critical strike of a boss's level in the sheet: the reference writes that apart.
            want=dict(strength=s[0],agility=s[1],intellect=s[3],spirit=s[13],mana=s[30],mp5=s[31],ap=s[14],armorPen=s[20],hit=q[12],spellHit=q[13],crit=q[14],spellCrit=q[15],expertise=q[27],hasteMult=1+q[20]/100)
            have=dict({k:p[k] for k in want},phys=p.stats.phys or 0);want['phys']=s[37]
            for k,v in want.items():assert abs(have[k]-v)<1e-6,(label(x),k,have[k],"expected",v)
            n+=1
    print("%d character sheets, 15 numbers each, equal to the reference OK"%n)
    return n
def sources(r,x):
    """Casts and damage a second, the engine beside the reference."""
    want={}
    for k,v in x["Actions"].items():
        q=want.setdefault(NAMES.get(k,k),[0,0]);q[0]+=v[0];q[1]+=v[1]
    have={k:(a.casts,a.dps) for k,a in r.abilities.items()}
    for k in sorted(set(want)|set(have),key=lambda k:-max(want.get(k,(0,0))[1],have.get(k,(0,0))[1])):
        a,q=have.get(k,(0,0)),want.get(k,(0,0))
        if max(a[0],q[0],a[1],q[1])>.05:print("    %-34s casts %7.2f vs %7.2f   dps %7.2f vs %7.2f  %+6.2f"%(k,a[0],q[0],a[1],q[1],a[1]-q[1]))
def compare(name,n,only=None,case="",detail=False):
    """Every case of a file: the gap, and what the change brings beside what it brings in the reference."""
    vm=load();E=vm.globals().DeltaSimEngine;rows,base=[],{}
    for x in cases(name):
        if only and x["Name"] not in only.split(",") or not all(w in label(x).split() for w in case.split()):continue
        r=E.Run(profile(vm,x,5 if name=="varied" else 0),n,luck(x["Name"],x["Duration"],x["State"],x["Targets"]))
        row=dict(name=x["Name"],case=x["GearName"],state=x["State"],duration=x["Duration"],targets=x["Targets"],n=x["N"],revision=x["Revision"],lua=r.dps,go=x["DPS"],error=100*(r.dps/x["DPS"]-1));note=""
        # A change is judged beside the usual fight of its build, in the same raid and as long.
        key=(x["Name"],x["State"],x["Duration"],x["Targets"])
        if x["GearName"]=="page":base[key]=row
        elif key in base:row.update(delta=r.dps-base[key]["lua"],reference=x["DPS"]-base[key]["go"]);note="   gain %+7.1f vs %+7.1f"%(row["delta"],row["reference"])
        print("%-48s %7.1f vs %7.1f %+6.2f%%%s"%(label(x),r.dps,x["DPS"],row["error"],note),flush=True)
        if detail:sources(r,x)
        rows.append(row)
    if rows:
        e=[abs(r["error"]) for r in rows];d=[abs(r["delta"]-r["reference"]) for r in rows if "delta" in r];worst=max(rows,key=lambda r:abs(r["error"]))
        wrong=["%s %s"%(r["name"],r["case"]) for r in rows if "delta" in r and abs(r["reference"])>=5 and r["delta"]*r["reference"]<=0]
        print("%s: %d cases, mean gap %.2f %%, max %.2f %% (%s %s %s %d x%d)%s%s"%(name,len(rows),statistics.mean(e),max(e),worst["name"],worst["case"],worst["state"],worst["duration"],worst["targets"],", a gain is %.1f DPS away"%statistics.mean(d) if d else "",", wrong signs: "+", ".join(wrong) if wrong else ""))
        if "--strict" in sys.argv:assert statistics.mean(e)<(.5 if name=="multi" else .3) and max(e)<1.5 and not wrong,(name,wrong)
    return rows
def worn(vm,line):
    """The usual raid fight with one change, written as the bench reads it: "12:21180", "-14:803", "mh:3824", "as:openArmor"."""
    b,target=sheet(vm,next(x for x in cases("refs") if label(x)=="cat page raid 180 x1"))
    for word in line.split(","):
        k,v=word.split(":")
        if k=="mh":b["stones"]={16:int(v)}
        elif k=="mob":target["mob"]=int(v)
        elif k=="buff":b["buffs"].pop("windfuryTotem");b["buffs"]["flametongueTotem"]=True
        elif k=="as":target["curseOfRecklessness"]=False
        elif k in("pot","bomb","extra","mana"):b["consumes"][int(v)]=True
        elif k=="trade":continue # the addon has it from the piece: no other trade can wear it
        elif k.startswith("-"):b["ench"][SLOTS[-int(k)]]=int(v)
        else:b["gear"][SLOTS[int(k)]]=int(v)
    p=vm.globals().DeltaSimProfiles.build(table(vm,b),table(vm,dict(duration=180,durationVariation=0,target=target)))
    assert not p.error,(line,p.error)
    return p
def wear(n,every=False):
    """Each piece: the whole fight, what it brings, and what its effects deal by themselves."""
    vm=load();E=vm.globals().DeltaSimEngine;page=next(x for x in cases("refs") if label(x)=="cat page raid 180 x1")
    usual,go=E.Run(profile(vm,page),n,4321),page["DPS"]
    rows,bad=[],[]
    for x in cases("wear"):
        r=E.Run(worn(vm,x["Line"]),n,4321)
        own=sum(a.dps for k,a in r.abilities.items() if usual.abilities[k] is None);error=100*(r.dps/x["DPS"]-1)
        gain,want=r.dps-usual.dps,x["DPS"]-go;wrong=abs(want)>5 and gain*want<0
        rows.append((abs(error),abs(gain-want),abs(own-x["Own"])))
        if every or abs(error)>.75 or wrong or abs(own-x["Own"])>max(.6,.08*x["Own"]):
            print("%-26s %-34s %7.1f vs %7.1f %+5.2f%%   gain %+6.1f vs %+6.1f   effects %5.2f vs %5.2f%s"%(x["Line"][:26],x["Label"][:34],r.dps,x["DPS"],error,gain,want,own,x["Own"],"  WRONG SIGN" if wrong else ""),flush=True)
        if abs(error)>1.5 or wrong:bad.append((x["Line"],round(error,2)))
    print("wear: %d lines, mean gap %.2f %%, max %.2f %%, a gain is %.1f DPS away, their effects %.2f DPS"%(len(rows),statistics.mean(r[0] for r in rows),max(r[0] for r in rows),statistics.mean(r[1] for r in rows),statistics.mean(r[2] for r in rows)))
    if "--strict" in sys.argv:assert not bad,bad
# The cases in the words of the reports (tools/package.py).
BUILDS=dict(cat="Chat",hybrid="Chat et ours")
OUTFITS=dict(page="tenue de sa page",staff="autre bâton",fast="arme rapide",one_hand="arme à une main",pummeler="Manual Crowd Pummeler",no_weapon="sans arme",no_trinket="bijou retiré",no_chest="torse retiré",ring="anneau remplacé",
 wolfshead="Wolfshead Helm",enchant="enchantement d’arme retiré",ferocity="Idol of Ferocity",dream="Idol of the Dream",howling="Howling Idol",attraction="Idol of Primal Attraction",tides="Idol of Shifting Tides",no_idol="sans idole")
def save(n):
    """What tools/proof.py, tools/status.py and tools/package.py read: one line a case, the gap in percent."""
    for kind,file in (("","refs"),("_multi","multi"),("_varied","varied")):
        rows=[]
        for r in compare(file,n):
            one=dict(token="DRUID.cat",name=r["name"],case=r["case"],label=BUILDS[r["name"]]+", "+OUTFITS[r["case"]],state=r["state"],duration=r["duration"],targets=r["targets"],dps=round(r["lua"],3),wow=round(r["go"],3),error=round(r["error"],4))
            if "delta" in r:one.update(delta=round(r["delta"],3),reference=round(r["reference"],3))
            rows.append(dict(one,n=n,wowN=r["n"],revision=r["revision"]))
        Path("tests","cat%s_results.json"%kind).write_text("[\n"+",\n".join(json.dumps(r,ensure_ascii=False) for r in rows)+"\n]\n",encoding="utf-8",newline="\n")
if __name__=="__main__":
    options=dict(re.fullmatch(r"--(\w+)=(.*)",a).groups() for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    words=[a for a in sys.argv[1:] if not a.startswith("--")]
    count=next((int(a) for a in words if a.isdigit()),300)
    names=[a for a in words if not a.isdigit()]
    if "--save" in sys.argv:
        save(count);sys.exit()
    if not names or "sheets" in names:sheets()
    for name in names or (*FILES,"wear"):
        if name=="wear":wear(count,"--all" in sys.argv)
        elif name!="sheets":compare(name,count,options.get("only"),options.get("case",""),"--detail" in sys.argv)
