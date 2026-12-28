"""The tanks against WoWSims Forever, on the three measures of a fight: what he takes, his threat, his damage (tools/tank_bench.go).

    python tests/tank_check.py                           every file of every tank, 300 fights each
    python tests/tank_check.py WARRIOR wear 1500         one change of gear at a time (tools/tank_wear.py)
    python tests/tank_check.py WARRIOR refs 2000 --only=balanced --case="page raid 45" --detail
                                                         one case, technique by technique, while a rule is being worked on
    python tests/tank_check.py --strict                  fails above 0.5 % on average or 2 % at worst on one measure, or on a wrong sign
    python tests/tank_check.py refs multi 3000 --save    writes the results that tools/proof.py reads

"refs" holds the cases of the page of the reference, "varied" fights whose length moves, "multi" several targets, "ways" one talent,
one habit or one people at a time, "own" a Bear whose boss bleeds by him alone, one to four of them. What the reference makes him do to himself is left out of what he takes, and the threat
of the heals of a weapon (1248759) out of his: a heal is loud for what it gives back alone, so it depends on the healer of the bench."""
import json,re,statistics,sys
from pathlib import Path
from check import luck
import modules
FILES=("refs","varied","multi","ways","own","wear")
TANKS=("WARRIOR","PALADIN","DRUID")
# What the bench took out of the list of the reference or off the boss, by its name there.
HABITS={"-11581":dict(thunder=False),"-11556":dict(demo=False),"-11574":dict(rend=False),"-11597":dict(sunder="none"),
 "-20924":dict(noConsecration=True),"-20308":dict(noCrusader=True),"righteous":dict(seal="righteous"),
 "-9907":dict(noFaerie=True),"-9898":dict(noRoar=True),"-5229":dict(noEnrage=True)}
GROUP=dict(WARRIOR=("powerWordFortitude","markOfTheWild","strengthOfEarthTotem","windfuryTotem","graceOfAirTotem","leaderOfThePack","greaterBlessingOfKings","greaterBlessingOfMight"),
 PALADIN=("arcaneIntellect","prayerOfSpirit","powerWordFortitude","markOfTheWild","windfuryTotem","graceOfAirTotem","battleShout","leaderOfThePack","manaSpringTotem","thorns",
  "greaterBlessingOfKings","greaterBlessingOfMight","greaterBlessingOfWisdom","judgementOfWisdom"),
 DRUID=("arcaneIntellect","prayerOfSpirit","markOfTheWild","powerWordFortitude","strengthOfEarthTotem","graceOfAirTotem","windfuryTotem","battleShout","devotionAura","manaSpringTotem",
  "retributionAura","greaterBlessingOfKings","greaterBlessingOfMight","thorns","judgementOfWisdom"))
MEASURES=(("taken",lambda x:x["DTPS"]-x["Own"]),("threat",lambda x:x["TPS"]-x["Actions"].get("1248759",(0,0,0))[2]),("damage",lambda x:x["DPS"]))
# What the reference calls each technique.
NAMES={"other_id:OtherActionAttack tag:14":"Main Hand","10610":"Windfury Totem","11567":"Heroic Strike","11567/1":"Heroic Strike","412609":"Deep Wounds","11574":"Rend","20569":"Cleave","11597":"Sunder Armor",
 "2687":"Bloodrage","11551":"Battle Shout","15851":"Dragonbreath Chili","23925":"Shield Slam","11601":"Revenge","11581":"Thunder Clap","11556":"Demoralizing Shout","2565":"Shield Block","20230/1":"Retaliation",
 "20240":"Retaliation","22858":"Retaliation","other_id:OtherActionAttack tag:15494":"Extra Attack: Ironfoe",
 "10333":"Holy Strike","20924":"Consecration","1280349":"Consecration","20414":"Judgement of Fury","20418":"Seal of Fury","1239570":"Holy Shield","1239570/2":"Holy Shield","456544":"Shieldsworn",
 "other_id:OtherActionAttack tag:1326084":"Reckoning","10301/2":"Retribution Aura","9910/1":"Thorns","20930":"Holy Shock","1311015":"Templar's Bulwark","20286":"Judgement of Righteousness","20287":"Seal of Righteousness",
 "9881/1":"Maul","9908":"Swipe","414647":"Lacerate","1235827":"Lacerate","1238070":"Primal Bite","9907":"Faerie Fire","9898":"Demoralizing Roar","10301/1":"Retribution Aura","1291099":"Sigmoid Revenge"}
# What the list of the reference loses by itself: shown, and left out of the averages. It asks how long Shield Slam still takes before a Sunder
# Armor or a Rend. Without the talent the question is dropped, and it never presses them again. Ours still does: with that one
# question answered as there, the three measures are within 0.14 % for both builds.
LOST=dict(WARRIOR=("shieldSlam",))
def load(token):
    return modules.load(token+".tank")
def dressed(vm,x,token):
    """The sheet of a reference case: what he wears, drinks and has learned, and what his group gives him."""
    g=vm.globals();M=g.DeltaSimProfiles
    first=next(i for i,b in g.DeltaSimClasses.active.builds.items() if b.role==g.DeltaSim.roles.now.key)
    b=M.preset(first,False,x["Race"])
    for slot,v in zip(M.slots.values(),x["Gear"]["items"]):b.gear[slot],b.ench[slot],b.suffix[slot]=v.get("id"),v.get("enchant"),v.get("random_suffix")
    for k,v in (x.get("Consumables") or {}).items():
        if k.endswith("Imbue_id"):b.stones[16]=v
        else:
            for i in v if isinstance(v,list) else (v,):b.consumes[i]=True
    b.talents,b.loose=g.DeltaSimCharacter.ParseTalentString(x["Talents"]),True
    b.buffs=vm.table_from({k:True for k in GROUP[token]} if x["State"]!="solo" else {})
    if "noWisdom" in (x.get("Habits") or ()):b.buffs.judgementOfWisdom=None
    for habit in x.get("Habits") or ():
        for k,v in HABITS.get(habit,{}).items():b.options[k]=v
    if token=="DRUID":b.options.bleeding="noBleed" not in (x.get("Habits") or ()) # his page counts on the bleed of somebody else (presets.ts), a choice of the player here
    return b
def profile(vm,x,token,variation=0):
    target=dict(level=63,armor=3731)
    if x["Targets"]>1:target["count"]=x["Targets"]
    if x.get("Foe"):target["mob"]=x["Foe"]
    if x["State"]!="solo":target.update(vm.globals().DeltaSimFoe.group.items())
    if "openArmor" in (x.get("Habits") or ()):target["exposeArmor"]=None
    if "weak" in (x.get("Habits") or ()):target.update(insectSwarm=False,curseOfWeakness=False,vindication=False)
    p=vm.globals().DeltaSimProfiles.build(dressed(vm,x,token),vm.table_from(dict(duration=x["Duration"],durationVariation=variation,target=vm.table_from({k:v for k,v in target.items() if v is not None}))))
    assert not p.error,(x["GearName"],p.error)
    return p
def measured(vm,p,n,seed):
    r=vm.globals().DeltaSimEngine.Run(p,n,seed)
    return r,{word:r.beside[word].mean for word,_ in MEASURES}
def techniques(r,x):
    """Casts and damage a second, the engine beside the reference, and the threat of the reference."""
    want={}
    for k,v in x["Actions"].items():
        name=NAMES.get(k,k)
        q=want.setdefault("Paw" if name=="Main Hand" and "Paw" in r.abilities else name,[0,0,0])
        for i in range(3):q[i]+=v[i]
    have={k:(a.casts,a.dps) for k,a in r.abilities.items()}
    for k in sorted(set(want)|set(have),key=lambda k:-max(want.get(k,(0,0))[1],have.get(k,(0,0))[1])):
        a,q=have.get(k,(0,0)),want.get(k,(0,0,0))
        if max(a[0],q[0],a[1],q[1])>.05:print("    %-34s casts %7.2f vs %7.2f   dps %7.2f vs %7.2f  %+6.2f   threat %7.1f"%(k,a[0],q[0],a[1],q[1],a[1]-q[1],q[2]))
def summary(name,rows):
    """The gaps of a table, then what a change brings: how long he holds, his threat and his damage."""
    e={w:[abs(r["error"][w]) for r in rows] for w,_ in MEASURES}
    print("%s: %d cases   "%(name,len(rows))+"   ".join("%s %.2f %% on average, %.2f %% at worst"%(w,statistics.mean(v),max(v)) for w,v in e.items()))
    moved=[r for r in rows if "gain" in r];wrong=[]
    if moved:
        # Under three quarters of a percent, the luck of the two simulators decides the sign.
        for w in ("hold","threat","damage"):
            wrong+=["%s (%s)"%(r["label"],w) for r in moved if abs(r["wanted"][w])>=.75 and r["gain"][w]*r["wanted"][w]<=0]
        print("   what a change brings, in % of the whole, on average away from the reference: "+", ".join("%s %.2f"%(w,statistics.mean(abs(r["gain"][w]-r["wanted"][w]) for r in moved)) for w in ("hold","threat","damage"))+
              ("   wrong signs: "+", ".join(wrong) if wrong else "   no wrong sign"))
    if "--strict" in sys.argv:assert all(statistics.mean(v)<.5 and max(v)<2 for v in e.values()) and not wrong,(name,wrong)
def gains(row,base,have,want):
    """What a change brings beside the case that it starts from, in percent of it."""
    (a,b),(c,d)=base,(have,want)
    row["gain"]={w:100*(c[w]/a[w]-1) for w in a};row["wanted"]={w:100*(d[w]/b[w]-1) for w in b}
def compare(token,name,n,only=None,case="",detail=False):
    vm=load(token);rows,base=[],{}
    data=json.loads(Path("tests/%s_tank_%s.json"%(token.lower(),name if name=="refs" else name+"_refs")).read_text(encoding="utf-8"))
    for x in data:
        label="%s %s %s %d x%d"%(x["Name"],x["GearName"],x["State"],x["Duration"],x["Targets"])
        if only and x["Name"]!=only or not all(w in label.split() for w in case.split()):continue
        p=profile(vm,x,token,5 if name=="varied" else 0)
        r,have=measured(vm,p,n*max(1,x["N"]//5000),luck(token,x["Name"],x["Duration"],x["State"]!="solo",x["Targets"])) # short fights, more of them
        want={w:f(x) for w,f in MEASURES}
        assert p.maxHealth==x["Life"],(label,p.maxHealth,x["Life"])
        row=dict(label=label,error={w:100*(have[w]/want[w]-1) for w in want});rows.append(row)
        a,b=(dict(hold=x["Life"]/q["taken"],threat=q["threat"],damage=q["damage"]) for q in (have,want))
        key=(x["Name"],x["State"],x["Duration"],x["Targets"])
        if x["GearName"]=="page":base[key]=(a,b)
        elif key in base:gains(row,base[key],a,b)
        print("%-52s"%label+"   ".join("%s %7.1f vs %7.1f %+5.2f%%"%(w,have[w],want[w],row["error"][w]) for w,_ in MEASURES)+
              ("   change "+" ".join("%+.1f/%+.1f"%(row["gain"][w],row["wanted"][w]) for w in ("hold","threat","damage")) if "gain" in row else ""),flush=True)
        if x["GearName"] in LOST.get(token,()):rows.remove(row)
        if detail:techniques(r,x)
    if rows:summary(token+" "+name,rows)
    if "--save" in sys.argv and name in ("refs","multi") and len(rows)==len(data):
        lines=[json.dumps(dict(token=token+".tank",label=r["label"],n=n*max(1,x["N"]//5000),wowN=x["N"],revision=x["Revision"],**{w:round(v,3) for w,v in r["error"].items()})) for r,x in zip(rows,data)]
        Path("tests/%s_tank%s_results.json"%(token.lower(),"" if name=="refs" else "_multi")).write_text("[\n"+",\n".join(lines)+"\n]\n",encoding="utf-8",newline="\n")
def wear(token,n,case=""):
    """Each change of gear in the raid of the page. The first line of the file has none."""
    vm=load(token);M=vm.globals().DeltaSimProfiles;C=vm.globals().DeltaSimCatalog;rows=[]
    slots=list(M.slots.values())
    page=next(x for x in json.loads(Path("tests/%s_tank_refs.json"%token.lower()).read_text(encoding="utf-8")) if x["GearName"]=="page" and x["State"]=="raid" and x["Duration"]==180)
    first=None
    for q in json.loads(Path("tests/%s_tank_wear_refs.json"%token.lower()).read_text(encoding="utf-8")):
        if first and case and q["Change"] not in case.split():continue
        x=json.loads(json.dumps(page));names=[]
        for word in re.split(r"[ ,]+",q["Change"].strip()) if q["Change"].strip() else ():
            slot,i=word.split(":");piece=x["Gear"]["items"][abs(int(slot))]
            if slot[0]=="-":piece["enchant"]=int(i) or None
            else:
                piece["id"]=int(i) or None
                if int(i):names.append(C["items"][int(i)].name)
                else:piece["enchant"]=None
        p=profile(vm,x,token);r,have=measured(vm,p,n if first else max(n,3000),luck(token,"wear"))
        want=dict(taken=q["Taken"],threat=q["TPS"],damage=q["DPS"])
        a,b=(dict(hold=q["Life"]/v["taken"],threat=v["threat"],damage=v["damage"]) for v in (have,want))
        label=(q["Change"] or "page")+" "+" + ".join(names)
        if p.maxHealth!=q["Life"]:print("    health",p.maxHealth,"vs",q["Life"])
        row=dict(label=label,error={w:100*(have[w]/want[w]-1) for w in want});rows.append(row)
        if first:gains(row,first,a,b)
        first=first or (a,b)
        print("%-46s"%label[:45]+"   ".join("%s %7.1f vs %7.1f %+5.2f%%"%(w,have[w],want[w],row["error"][w]) for w,_ in MEASURES)+
              ("   change "+" ".join("%+.1f/%+.1f"%(row["gain"][w],row["wanted"][w]) for w in ("hold","threat","damage")) if "gain" in row else ""),flush=True)
    summary(token+" wear",rows)
if __name__=="__main__":
    options=dict(re.fullmatch(r"--(\w+)=(.*)",a).groups() for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    words=[a for a in sys.argv[1:] if not a.startswith("--")]
    count=next((int(a) for a in words if a.isdigit()),300)
    for token in [a for a in words if a in TANKS] or TANKS:
        for name in [a for a in words if a in FILES] or FILES:
            if name=="own" and token!="DRUID":continue
            if name=="wear":wear(token,count,options.get("case",""))
            else:compare(token,name,count,options.get("only"),options.get("case",""),"--detail" in sys.argv)
