"""The Shaman who strikes against WoWSims Forever: the usual cases, several targets, a length that changes from one fight to
the next, his gear, his talents and his habits one by one. tests/enhancement.py holds his rules, one by one too.

    python tests/enhancement_check.py                       the usual cases, 300 fights each
    python tests/enhancement_check.py gear 2000             one file, more fights
    python tests/enhancement_check.py wear 1000             every piece with an effect, one at a time (tools/enhancement_wear.py)
    python tests/enhancement_check.py any 1000              characters at random, one fight each (--only=12 shows one, technique by
                                                            technique when --path= names a file of the bench that RS_OUT wrote)
    python tests/enhancement_check.py refs 2000 --case="bis raid 45" --detail
                                                            some cases, technique by technique, while a rule is being worked on
    python tests/enhancement_check.py all 3000 --parallel --save
                                                            everything, on every core, written in the tests/enhancement_*results.json: the usual
                                                            cases and those with several targets, that tools/proof.py reads,
                                                            the varied lengths, and the changes one by one (gear)
    python tests/enhancement_check.py --strict              fails where docs/CHAMAN.md says that it does not go"""
import json,re,statistics,sys
from concurrent.futures import ProcessPoolExecutor
from contextlib import nullcontext
from pathlib import Path
import modules
from check import luck
TOKEN="SHAMAN.enhancement"
# The places of the game, as the reference numbers them (ItemSlot). The axe that goes with a piece of the left hand.
PLACE={1:0,2:1,3:2,15:3,5:4,9:5,10:6,6:7,7:8,8:9,11:10,13:12,16:14,17:15,18:16}
AXE=18828
FILES=("refs","varied","multi","gear","habits","talents")
# Where --save writes each list. The changes of his gear, his habits and his talents share a file.
SAVED=dict(refs="",varied="varied_",multi="multi_",gear="gear_",habits="gear_",talents="gear_")
IMBUES={"FlametongueWeapon":"flametongue","FrostbrandWeapon":"frostbrand","RockbiterWeapon":"rockbiter","NoImbue":"none"}
# What the reference calls each source, where the engine has another name for it.
NAMES={"other_id:OtherActionAttack tag:14":"Main Hand","439440":"Windfury Weapon","10610":"Windfury Totem","17364":"Stormstrike","15208":"Lightning Bolt","408477":"Lightning Bolt overload","10605":"Chain Lightning",
 "408484":"Chain Lightning overload","10414":"Earth Shock","10473":"Frost Shock","10448":"Flame Shock","29228":"Flame Shock","408345":"Fire Nova","408345/1":"Fire Nova","10587":"Magma Totem","10587/1":"Magma Totem",
 "10438":"Searing Totem","10436":"Searing Totem","10438/1":"Searing Totem","10614":"Windfury Totem","10442":"Strength of Earth Totem","25361":"Strength of Earth Totem","10627":"Grace of Air Totem","25359":"Grace of Air Totem",
 "10497":"Mana Spring Totem","1325256":"Mana Tide Totem","425336":"Rage of the Farseer","15851":"Dragonbreath Chili","20572":"Blood Fury","20554":"Berserking","16166":"Lightning Mastery","16188":"Nature's Swiftness",
 "10445":"Flametongue Weapon","10444":"Flametongue Weapon","16353":"Frostbrand Weapon","16352":"Frostbrand Weapon","27655":"Flame Lash","23687":"Lightning Strike","1306622":"Rotcleaver","1308131":"Prism of Duality","1308132":"Prism of Duality",
 "item_id:260814":"SAF-T Clever Dynamite","350026":"Shadow Oil","item_id:13444":"Major Mana Potion","item_id:12662":"Demonic Rune","item_id:13965":"Blackhand's Breadth","item_id:9449":"Manual Crowd Pummeler"}
def fights():
    """WoWSims uses two trinkets of one cooldown in the order of their slots, DeltaSim in the best order (UseOrder.lua): here, his."""
    vm=modules.load(TOKEN);vm.execute("DeltaSimUseOrder.sort=function() end");return vm
# What the reference calls the buffs of a group, for the characters drawn at random (enhancement.py asks).
plain=lambda *names:{n:(n,True) for n in names}
RAID=dict(plain("arcaneIntellect","prayerOfSpirit","markOfTheWild","powerWordFortitude","windfuryTotem","flametongueTotem","furiousHowl","leaderOfThePack","moonkinAura","campLodestone","campSharpeningWheel","campFirstAidKit","campIncenseCandle",
  "campFactionBanner","campEnchantedLute","campFishBowl","campManaWell","campChair","trueshotAura"),strengthOfEarthTotem=("strengthOfEarthTotem",1),strengthOfEarthTotem2=("strengthOfEarthTotem",2),
 graceOfAirTotem=("graceOfAirTotem",1),graceOfAirTotem2=("graceOfAirTotem",2),battleShout=("battleShout",1),battleShout2=("battleShout",2))
PARTY=dict(plain("bloodPact","admiralsHat","headmastersCharge"),manaSpringTotem=("manaSpringTotem","TristateEffectImproved"),atieshMage=("atieshMage",1),atieshWarlock=("atieshWarlock",1),atieshDruid=("atieshDruid",1))
OWN=dict(plain("greaterBlessingOfKings"),greaterBlessingOfMight=("greaterBlessingOfMight",1),greaterBlessingOfMight2=("greaterBlessingOfMight",2),greaterBlessingOfWisdom=("greaterBlessingOfWisdom",1))
SITS={"NoImbue":"none","WindfuryWeapon":None,"RockbiterWeapon":"rockbiter"}
DEBUFFS=dict(plain("sunderArmor","exposeArmor","curseOfElements","curseOfRecklessness","faerieFire","giftOfArthas"),judgementOfWisdom=("judgementOfWisdom",True))
def character(vm,s):
    """A character of the reference (proto.IndividualSimSettings) and his fight, as a sheet of the addon."""
    t=vm.table_from;g=vm.globals();me=s["player"];c=me["consumables"]
    b=dict(gear={},ench={},suffix={},buffs={},consumes={},stones={},poisons={})
    for slot,i in zip(g.DeltaSimProfiles.slots.values(),me["equipment"]["items"]):
        for field,word in (("gear","id"),("ench","enchant"),("suffix","randomSuffix")):
            if i.get(word):b[field][slot]=i[word]
    for names,given in ((RAID,s["raidBuffs"]),(PARTY,s["partyBuffs"]),(OWN,me["buffs"])):
        for name,(field,value) in names.items():
            if given.get(field)==value:b["buffs"][name]=True
    if s["debuffs"].get("judgementOfWisdom"):b["buffs"]["judgementOfWisdom"]=True
    for id in [c.get(k) for k in ("flaskId","foodId","conjuredId","explosiveId","resourcePotId")]+c.get("elixirIds",[])+c.get("extraIds",[]):
        if id:b["consumes"][id]=True
    if c.get("mhImbueId"):b["stones"][16]=c["mhImbueId"]
    b={k:t(v) for k,v in b.items()};b.update(race=me["race"].removeprefix("Race"),level=60,loose=True,options=t(dict(imbue=SITS[me["enhancementShaman"]["options"]["classOptions"]["imbueMh"]])))
    b=t(b);b.talents=g.DeltaSimCharacter.ParseTalentString(me["talentsString"])
    fight=s.get("encounter") or {};first=(fight.get("targets") or [{}])[0]
    target=dict(level=first.get("level") or 63,armor=3731,mob=first.get("mobType") or None,sunder=s["debuffs"].get("sunderArmor"),**{k:s["debuffs"].get(k) for k in ("exposeArmor","curseOfElements","curseOfRecklessness","faerieFire","giftOfArthas")})
    if len(fight.get("targets") or [])>1:target["count"]=len(fight["targets"])
    return g.DeltaSimProfiles.build(b,t(dict(duration=fight.get("duration") or 180,durationVariation=0,target=t(target))))
def dressed(vm,x):
    """The sheet of the addon that wears what a case of the reference wears."""
    g=vm.globals();M=g.DeltaSimProfiles
    b=M.preset(next(i for i,q in g.DeltaSimClasses.active.builds.items() if q.role=="enhancement"),x["State"]!="solo",x["Race"])
    b.talents=g.DeltaSimCharacter.ParseTalentString(x["Talents"]);b.loose=True
    for slot,v in zip(M.slots.values(),x["Gear"]["items"]):
        b.gear[slot],b.ench[slot],b.suffix[slot]=v.get("id") or None,v.get("enchant"),v.get("randomSuffix")
    c=x.get("Consumes") or {}
    for id in [c.get(k) for k in ("flask_id","food_id","conjured_id","explosive_id","resource_pot_id","offensive_pot_id")]+c.get("elixir_ids",[])+c.get("extra_ids",[]):
        if id:b.consumes[id]=True
    if c.get("mhImbue_id"):b.stones[16]=c["mhImbue_id"]
    b.options.imbue=IMBUES.get(x.get("Imbue"))
    # How he plays: "noFlame", "air=grace". A buff of the group that comes or goes: "+battleShout", "-windfuryTotem".
    for word in x.get("Habits") or ():
        key,_,value=word.partition("=")
        if key[0] in "+-":b.buffs[key[1:]]=key[0]=="+" or None
        elif key[0]!="!":b.options[key]=value or True
    return b
def profile(vm,x,variation=0):
    """The fight of a case: his sheet, his habits, his target. "!sunder" takes a weakness away from the target."""
    target=dict(level=x.get("Level") or 63,armor=3731,sunder=True,curseOfElements=True,curseOfRecklessness=True,giftOfArthas=True)
    if x.get("Mob"):target["mob"]=x["Mob"]
    if x["Targets"]>1:target["count"]=x["Targets"]
    for word in x.get("Habits") or ():
        if word[0]=="!":target[word[1:]]=False
    p=vm.globals().DeltaSimProfiles.build(dressed(vm,x),vm.table_from(dict(duration=x["Duration"],durationVariation=variation,target=vm.table_from(target))))
    assert not p.error,(x["GearName"],p.error)
    return p
def techniques(r,x):
    """Casts, blows and damage a second of each source, the engine beside the reference."""
    want={}
    for k,v in x["Actions"].items():
        q=want.setdefault(NAMES.get(k,k),[0]*8)
        for i,n in enumerate(v):q[i]+=n
    have={}
    for k,a in r.abilities.items():
        q=have.setdefault("Flame Shock" if k=="Flame Shock burn" else k,[0]*8)
        for i,n in enumerate((a.casts,a.dps,a.hits,a.crits,a.miss,a.dodge,a.glance,a.ticks)):q[i]+=n or 0
    none,lines=[0]*8,[]
    for k in sorted(set(want)|set(have),key=lambda k:-max(want.get(k,none)[1],have.get(k,none)[1])):
        a,q=have.get(k,none),want.get(k,none)
        if max(a+q)>.05:lines.append("    %-26s casts %6.2f %6.2f  dps %6.1f %6.1f %+5.1f  hits %6.2f %6.2f  crits %5.2f %5.2f  miss %5.2f %5.2f  dodge %4.2f %4.2f  glance %5.2f %5.2f  ticks %5.2f %5.2f"%(
            k[:26],a[0],q[0],a[1],q[1],a[1]-q[1],a[2],q[2],a[3],q[3],a[4],q[4],a[5],q[5],a[6],q[6],a[7],q[7]))
    return lines
def cases(name,path=None):return json.loads(Path(path or "tests/enhancement%s_refs.json"%("_"+name if name!="refs" else "")).read_text(encoding="utf-8"))
ADDON=[] # one for each process
def play(job):
    """One case, whole: (list, its file, its place there, fights, technique by technique?)."""
    name,path,place,n,detail=job
    if not ADDON:ADDON.append(fights())
    # The changes of one outfit share their luck: what they bring is what the table compares.
    x=cases(name,path)[place];r=ADDON[0].globals().DeltaSimEngine.Run(profile(ADDON[0],x,5 if name=="varied" else 0),n,luck(x["Duration"],x["State"],x["Targets"]))
    return r.dps,techniques(r,x) if detail else ()
USUAL="WindshaperSkyborne" # the people of his page (defaults.siml)
def compare(name,n,case="",detail=False,path=None):
    """Every case of a file: the gap, and what a change brings beside what it brings in the reference. --parallel uses every core."""
    rows,base,todo=[],None,[]
    for place,x in enumerate(cases(name,path)):
        label="%s %s %d%s%s"%(x["GearName"],x["State"],x["Duration"]," x%d"%x["Targets"] if x["Targets"]>1 or name=="multi" else "","" if x["Race"]==USUAL else " "+x["Race"])
        if all(w in label.split() for w in case.split()):todo.append((label,x,(name,path,place,n,detail)))
    jobs=[job for *_,job in todo]
    with (ProcessPoolExecutor() if "--parallel" in sys.argv and not detail else nullcontext()) as pool:
        for (label,x,_),(dps,lines) in zip(todo,pool.map(play,jobs) if pool else map(play,jobs)):
            row=dict(token=TOKEN,list=name,name=label,targets=x["Targets"],duration=x["Duration"],state=x["State"],lua=dps,go=x["DPS"],error=100*(dps/x["DPS"]-1),n=n,wowN=x["N"],revision=x["Revision"]);note=""
            usual=x["GearName"]=="pre" and x["Race"]==USUAL and x["State"]=="raid" and x["Duration"]==180 and not x.get("Habits") and not x.get("Imbue")
            if usual and name!="multi":base=row
            elif base and x["State"]=="raid" and x["Duration"]==180 and x["GearName"]!="bis" and name in ("refs","gear","habits","talents"):
                row.update(delta=dps-base["lua"],reference=x["DPS"]-base["go"]);note="   gain %+6.1f vs %+6.1f"%(row["delta"],row["reference"])
            if detail or "--quiet" not in sys.argv:print("%-34s %7.1f vs %7.1f %+6.2f%%%s"%(label,dps,x["DPS"],row["error"],note),*lines,sep="\n",flush=True)
            rows.append(row)
    if rows:
        e=[abs(r["error"]) for r in rows];d=[abs(r["delta"]-r["reference"]) for r in rows if "delta" in r]
        wrong=[r["name"] for r in rows if "delta" in r and abs(r["reference"])>=5 and r["delta"]*r["reference"]<=0]
        print("%s: %d cases, mean gap %.2f %%, max %.2f %% (%s)%s%s"%(name,len(rows),statistics.mean(e),max(e),max(rows,key=lambda r:abs(r["error"]))["name"],", a gain is %.1f DPS away"%statistics.mean(d) if d else "",", wrong signs: "+", ".join(wrong) if wrong else ""))
        if "--strict" in sys.argv:assert statistics.mean(e)<(.5 if name=="multi" else .3) and max(e)<1.5 and not wrong,(name,wrong)
    return rows
def wear(n,only=None,path=None):
    """Each piece in its place of the buffed pre-raid outfit: the whole fight, and what its own effects deal."""
    vm=fights();g=vm.globals();E=g.DeltaSimEngine
    usual=next(x for x in json.loads(Path("tests/enhancement_refs.json").read_text(encoding="utf-8")) if x["GearName"]=="pre" and x["State"]=="raid" and x["Duration"]==180 and x["Race"]==USUAL)
    def fight(*pieces):
        x=json.loads(json.dumps(usual))
        for slot,id in pieces:x["Gear"]["items"][PLACE[slot]]["id"]=id
        r=E.Run(profile(vm,x),n,luck("wear"));return r.dps,{k:a.dps for k,a in r.abilities.items()}
    plain={False:fight(),True:fight((16,AXE))};rows=[]
    # A creature that a piece calls strikes under the name of his own swings in the reference: its share cannot be told apart.
    def called(id):
        row=g.DeltaSimItems["items"][id];return bool(row and row.onUse and row.onUse.custom=="guardian")
    for q in json.loads(Path(path or "tests/enhancement_wear_refs.json").read_text(encoding="utf-8")):
        if only and str(q["Id"]) not in only.split(","):continue
        left=q["Slot"]==17
        dps,parts=fight(*([(16,AXE)] if left else []),(q["Slot"],q["Id"]))
        own,gain=sum(v for k,v in parts.items() if k not in plain[left][1]),dps-plain[left][0]
        wrong=abs(q["Gain"])>5 and gain*q["Gain"]<0
        row=dict(id=q["Id"],error=100*(dps/q["DPS"]-1),away=gain-q["Gain"],own=own-q["Own"] if max(own,q["Own"])>.05 and not called(q["Id"]) else None,wrong=wrong);rows.append(row)
        if only or "--all" in sys.argv or abs(row["error"])>1 or wrong or abs(row["own"] or 0)>max(.6,.08*q["Own"]):
            print("%-6d %-34s %7.1f vs %7.1f %+5.2f%%  gain %+6.1f vs %+6.1f  effects %6.2f vs %6.2f%s"%(q["Id"],g.DeltaSimCatalog["items"][q["Id"]].name[:34],dps,q["DPS"],row["error"],gain,q["Gain"],own,q["Own"],"  WRONG SIGN" if wrong else ""),flush=True)
    e=[abs(r["error"]) for r in rows];o=[abs(r["own"]) for r in rows if r["own"] is not None];wrong=[r["id"] for r in rows if r["wrong"]]
    print("wear: %d pieces, mean gap %.2f %%, max %.2f %%, a gain is %.1f DPS away, their effects %.2f DPS%s"%(len(rows),statistics.mean(e),max(e),statistics.mean(abs(r["away"]) for r in rows),statistics.mean(o) if o else 0,", wrong signs: %s"%wrong if wrong else ""))
    if "--strict" in sys.argv:assert statistics.mean(e)<.5 and max(e)<2 and not wrong,wrong
    return rows
def anyone(n,only=None,path=None):
    """Characters at random, in any pieces, with any talents, buffs, drinks and enemies (enhancement.py asks): whole fights."""
    vm=fights();E=vm.globals().DeltaSimEngine;rows=[]
    for j,x in enumerate(json.loads(Path(path or "tests/enhancement_any_refs.json").read_text(encoding="utf-8"))):
        if only and str(j) not in only.split(","):continue
        p=character(vm,x["Settings"]);assert not p.error,p.error
        r=E.Run(p,n,luck("any",j));error=100*(r.dps/x["DPS"]-1);rows.append(abs(error))
        # How far chance alone takes the two means, in standard errors.
        far=(r.dps-x["DPS"])/(r.stdev**2/n+x["SD"]**2/x["N"])**.5
        if only or "--all" in sys.argv or abs(error)>1 or abs(far)>4:
            print("%-4d %7.1f vs %7.1f %+6.2f%%  %+5.1f standard errors"%(j,r.dps,x["DPS"],error,far),*(techniques(r,x) if (only or "--detail" in sys.argv) and "Actions" in x else ()),sep="\n",flush=True)
    print("any: %d characters, mean gap %.2f %%, max %.2f %%"%(len(rows),statistics.mean(rows),max(rows)))
    if "--strict" in sys.argv:assert statistics.mean(rows)<.3 and max(rows)<1.5
if __name__=="__main__":
    options=dict(re.fullmatch(r"--(\w+)=(.*)",a).groups() for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    words=[a for a in sys.argv[1:] if not a.startswith("--")]
    count=next((int(a) for a in words if a.isdigit()),300)
    names=[a for a in words if not a.isdigit()] or ["refs"]
    kept={}
    for name in FILES if names==["all"] else names:
        if name in ("wear","any"):(wear if name=="wear" else anyone)(count,options.get("only"),options.get("path"))
        else:kept[name]=compare(name,count,options.get("case",""),"--detail" in sys.argv,options.get("path"))
    if "--save" in sys.argv:
        assert not {"case","path"}&set(options) and not {"gear","habits","talents"}&set(kept)-set(kept if {"gear","habits","talents"}<=set(kept) else ()),"a file is written whole"
        for file in dict.fromkeys(SAVED[name] for name in kept):
            rows=[r for name in kept if SAVED[name]==file for r in kept[name]]
            Path("tests/enhancement_%sresults.json"%file).write_text("[\n"+",\n".join(json.dumps(r,separators=(",",":")) for r in rows)+"\n]\n",encoding="utf-8",newline="\n")
