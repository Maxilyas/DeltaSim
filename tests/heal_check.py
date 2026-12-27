"""The healers beside WoWSims Forever: the healing per second of each case, and that of each spell. The reference casts the list that DeltaSim
plays (Healers.lua, H.plan), written in its own language, on the same character: what is compared is what each heal does, costs and sets off.
Here is the Priest, and what every healer shares; tests/heal_paladin.py changes what is his own and takes the same words.

python tests/heal_check.py                 every stored case, DELTASIM_N fights each (3000), .5 % allowed, --save for tools/proof.py
python tests/heal_check.py --only text     the cases whose name holds this text, with each spell
python tests/heal_check.py cases file      writes the cases for tools/heal_bench.go, whose answer is tests/heal_refs.json (docs/PRETRE.md)"""
import itertools,json,os,sys
from pathlib import Path
import modules
from check import luck
REFS,RESULTS=Path("tests/heal_refs.json"),Path("tests/heal_results.json")
TOKEN,RACE="PRIEST.heal","Undead"
SLOTS=(1,2,3,15,5,9,10,6,7,8,11,12,13,14,16,17,18)
RACES=dict(HighOrderSkyborne="RaceHighOrderSkyborne",WindshaperSkyborne="RaceWindshaperSkyborne")
# ---- the cases: name -> (build, how). how: race, group, time, raid (False alone), talents {name: rank}, gear {slot: id}, ench, sets of
# pieces, options, buffs, consumes (what is taken away is False).
def cases():
    out={}
    def put(name,build,**how):out[name]=(build,how)
    for build in ("disc","holy"):
        for group in (1,5):
            # Not a round number: half of the heals would then end with the fight itself.
            for seconds in (15,45,180,300):put("%s %d %d"%(build,group,seconds),build,group=group,time=seconds+.7)
            put("%s %d 45 alone"%(build,group),build,group=group,time=45.7,raid=False)
            put("%s %d 180 alone"%(build,group),build,group=group,time=180.7,raid=False)
    # One change at a time from here: a talent taken away, another people, a book, a piece, a set. A fight of three minutes, where mana counts.
    def one(build,name,**how):
        group=1 if build=="disc" else 5
        put("%s %d %s"%(build,group,name),build,**{**dict(group=group,time=180.7),**how})
    for name in ("atieshPriest","manaTideTotems","darkInspiration","moonkinAura","powerInfusions","innervates"):
        one("disc",name,buffs={name:True});one("holy",name,buffs={name:True})
    for build,names in TALENTS.items():
        for name in names.split():one(build,"without "+name,talents={name:0})
    for race in ("Human","Dwarf","NightElf","Troll","Gnome"):
        one("disc",race,race=race);one("holy",race,race=race)
    for build in ("disc","holy"):one(build,"books",options=dict(bookGreaterHeal=True,bookPrayerOfHealing=True,bookRenew=True))
    for i,name in TRINKETS.items():
        one("disc",name,gear={14:i});one("holy",name,gear={14:i})
    for i,name in STAFFS.items():one("holy",name,gear={16:i,17:0},ench={16:0});one("disc",name,gear={16:i,17:0},ench={16:0})
    for i,name in ENCHANTS.items():one("disc",name,gear={16:18608,17:0},ench={16:i});one("holy",name,gear={16:18608,17:0},ench={16:i})
    for name,gear in SETS.items():one("disc",name,gear=gear);one("holy",name,gear=gear)
    for build,group in (("disc",1),("disc",5),("holy",1),("holy",5)):put("%s %d raid gear"%(build,group),build,group=group,time=180.7,gear=RAID,ench={16:0})
    return out
TALENTS=dict(disc="twinDisciplines improvedPowerWordShield innerFocus meditation mentalAgility mentalStrength renewedHope soulWarding penance powerInfusion divineAegis",
    holy="improvedRenew holySpecialization divineFury improvedHealing spiritualHealing spiritualGuidance holyBinding litanyOfLight prayerOfMending meditation")
TRINKETS={18820:"Talisman of Ephemeral Power",19288:"Blue Dragon",19950:"Hero Charm",19958:"Hazza'rah's Charm",20636:"Hibernation Crystal",22678:"Talisman of Ascendance",23046:"Essence of Sapphiron",
    23047:"Eye of the Dead",249473:"Dormant Heart",18371:"Mindtap Talisman",11819:"Second Wind",20525:"Earthen Sigil",23027:"Warmth of Forgiveness",270226:"Golden Banana",272438:"Weakness Analyzer",10659:"Shard of the Splithooves"}
STAFFS={18608:"Benediction",22631:"Atiesh"}
SETS={"Devout":{5:16690,8:16691,10:16692,1:16693,7:16694,3:16695,6:16696,9:16697},"Virtuous":{7:226946,1:226947,6:226948,9:226949,10:226950,3:226951,8:226952,5:226960},
    "Oracle":{1:21348,8:21349,3:21350,5:21351,7:21352},"Faith":{5:22512,7:22513,1:22514,3:22515,8:22516,6:22518,9:22519,10:22517,11:23061},"Conviction":{5:280912,10:280913,8:280914,7:280915,3:280917,1:280918},
    "Warlord":{10:273431,3:273433,5:273435,7:273436,1:273434,8:273429},"Confessor":{13:19958,3:19841,6:19842,9:19843,2:19594}}
RAID={1:22514,2:23058,3:22515,15:21583,5:22512,9:21604,10:22517,6:21582,7:22513,8:22516,11:275983,12:19140,16:18608,17:0,18:278667}
ENCHANTS={7941:"Grand Arcanist",8216:"Insight",8217:"Revelation"}
# In this fight a second Greater Heal follows the one that Inner Focus made free. The reference still reads it as free when it chooses what comes
# next, then pays for it: it finds one more shield than DeltaSim, in twenty-one. Without Inner Focus nothing is left of the gap.
# With Mana Tide Totem, both cast the same 41 heals for 66 seconds, then his mana passes his pace by a hair on one side and not on the other. At
# 172 seconds the gap is 1.4 %, at 150, 188, 195, 210 and 240 .14 % at most. A fight of one length only does that: in the addon a healer's fights vary.
KNOWN={"disc 1 300":1,"holy 5 manaTideTotems":.6}
# ---- one side: DeltaSim
def load(token="PRIEST.disc"):
    """The two trinkets of a case go in the order of their slots, as in WoWSims (UseOrder.lua finds a better one)."""
    vm=modules.load(token);vm.execute("DeltaSimUseOrder.sort=function() end")
    # Renewed Hope gives ten points of critical strike in the text and in the row of its spell; that revision adds a hundredth of it
    # (sim/priest/renewed_hope.go: Percent() to a number already in per cent). The comparison follows it, the addon does not.
    vm.execute("local t=DeltaSimCasters.class.talents.renewedHope;if t then for i,v in ipairs(t[1]) do t[1][i]=v/100 end end")
    # Eye of the Dead raises the next five heals (spell 28780, five charges); that revision raises all those of its thirty seconds.
    vm.execute("DeltaSimCasters.uses[23047].casts=nil")
    return vm
def profile(vm,build,how):
    g=vm.globals();M=g.DeltaSimProfiles
    j=next(i for i,b in g.DeltaSimClasses.active.builds.items() if b.name.endswith("."+build))
    b=M.preset(j,False,how.get("race",RACE));b.loose=True
    M.prepareRaid(b,how.get("raid",True))
    for word,table in (("talents",b.talents),("gear",b.gear),("ench",b.ench),("buffs",b.buffs),("consumes",b.consumes),("options",b.options)):
        for k,v in how.get(word,{}).items():table[k]=v or None
    b.options.group=how["group"] if how["group"]>1 else None
    p=M.build(b,vm.table_from(dict(duration=how["time"],durationVariation=0)))
    p.durationVariation=0 # one length on both sides: in the addon a healer's fights vary (Healers.lua)
    assert not p.error,(build,how,p.error)
    return b,p
PLAN='''function(p)
 local H,out=DeltaSimClasses.active.combat.healer
 local plan=H.plan
 H.plan=function(...) out=plan(...);return out end
 DeltaSimEngine.Run(p,1,1)
 H.plan=plan
 return out
end'''
# ---- the other side: a player as the pages of WoWSims save it
def spec(how):return {"class":"ClassPriest","healerPriest":{"options":{"classOptions":{"armor":"InnerFire"},"prayerOfMendingJumps":5 if how["group"]>1 else 1}}}
def player(vm,b,p,how,plan):
    g=vm.globals();db=g.DeltaSimCatalog
    items=[]
    for slot in SLOTS:
        one={}
        for key,table in (("id",b.gear),("enchant",b.ench),("randomSuffix",b.suffix)):
            if table[slot]:one[key]=int(table[slot])
        items.append(one if "id" in one else {})
    drinks=dict(elixirIds=[],extraIds=[])
    for i in b.consumes:
        row=db.consumes[i];kind=row.kind
        if row.group=="Imbue":drinks["mhWeaponImbueId"]=i
        elif kind==1:drinks["resourcePotId"]=i
        elif kind==12:drinks["conjuredId"]=i
        elif kind==2:drinks["flaskId"]=i
        elif kind==3:drinks["foodId"]=i
        elif kind==11:drinks["elixirIds"].append(i)
        else:drinks["extraIds"].append(i)
    if b.stones[16]:drinks["mhImbueId"]=b.stones[16]
    drinks["elixirIds"].sort()
    on={k for k,v in b.buffs.items() if v}
    raid={k:True for k in on&{"arcaneIntellect","prayerOfSpirit","markOfTheWild","powerWordFortitude","moonkinAura"}}
    party={k:5 if k=="darkInspiration" else 1 for k in on&{"atieshPriest","manaTideTotems","darkInspiration"}} # the ranks of the talent
    if "manaSpringTotem" in on:party["manaSpringTotem"]="TristateEffectImproved"
    mine={}
    if "greaterBlessingOfKings" in on:mine["greaterBlessingOfKings"]=True
    if "greaterBlessingOfWisdom" in on:mine["greaterBlessingOfWisdom"]=1
    mine.update({k:1 for k in on&{"innervates","powerInfusions"}})
    left=on-set(raid)-set(party)-set(mine)-{"judgementOfWisdom"}
    assert not left,left
    who={"apiVersion":2,"name":"Player","race":RACES.get(p.race,"Race"+p.race),**spec(how),"equipment":{"items":items},"consumables":drinks,"buffs":mine,
        "talentsString":g.DeltaSimCharacter.TalentString(b.talents),"profession1":"Tailoring","profession2":"Enchanting",
        "reactionTimeMs":150,"reactionTimeMaxMs":350,"channelClipDelayMs":100,"channelClipDelayMaxMs":250,"distanceFromTarget":20,"rotation":{"type":"TypeAPL","priorityList":apl(b,p,how,plan,db)}}
    return who,raid,party
def someone(i):return {"type":"Player","index":i}
def action(spell,target,*when,tag=0):
    what={"spellId":spell}
    if tag:what["tag"]=tag
    one={"castSpell":{"spellId":what,"target":someone(target)}}
    if len(when)==1:one["condition"]=when[0]
    elif when:one["condition"]={"and":{"vals":list(when)}}
    return {"action":one}
RENEWS=(10927,10929,25315)
def least(what,than):return {"cmp":{"op":"OpGe","lhs":{what:{}},"rhs":than}}
def bare(spell,i,aura):return {"auraIsInactive":{"sourceUnit":someone(i),"auraId":{"spellId":aura}}}
def apl(b,p,how,plan,db):
    """The rule of own.list (PriestHeal.lua) in the language of WoWSims: the fast list, the thrifty one, then its best heal alone."""
    out=[{"action":{"autocastOtherCooldowns":{}}}]
    group=how["group"];people=[1] if group==1 else [1,2,3,4,0]
    ids={"Dark Sacrifice":{"spellId":1277328},**{db.consumes[i].name:{"itemId":i} for i in b.consumes},**{db["items"][i].name:{"itemId":i} for i in b.gear.values() if i}}
    springs=[(one.gives,{"spellIsReady":{"spellId":ids[one.name]}}) for i,one in plan.springs.items() if isinstance(i,int)]
    # The share of his mana that a share of the fight costs at two thirds of full speed.
    speed=plan.pace*p.duration/p.mana
    def covers(ready):
        have={"math":{"op":"OpAdd","lhs":{"currentManaPercent":{}},"rhs":{"const":{"val":"%.5f"%(sum(n for n,_ in ready)/p.mana)}}}}
        return {"and":{"vals":[{"cmp":{"op":"OpGe","lhs":have,"rhs":{"math":{"op":"OpMul","lhs":{"remainingTimePercent":{}},"rhs":{"const":{"val":"%.5f"%speed}}}}}}]+[x for _,x in ready]}}
    fast={"or":{"vals":[covers(ready) for n in range(len(springs)+1) for ready in itertools.combinations(springs,n)]}}
    rich={"or":{"vals":[least("currentManaPercent",{"remainingTimePercent":{}})]+[x for _,x in springs]}}
    def lines(order,*when):
        guards=[]
        for one in order.values():
            spell=one.spell.row.id
            times=[*when,*[g for cost,g in guards if cost>one.spell.cost]]+([least("remainingTime",{"const":{"val":"%.3fs"%one.least}})] if one.least>0 else [])
            if spell==10901:out.extend(action(spell,i,*times,bare(spell,i,6788)) for i in people)
            elif spell in RENEWS:out.extend(action(spell,i,*times,*(bare(spell,i,rank) for rank in RENEWS)) for i in people) # one rank at a time
            elif spell==1316995:out.append(action(1316991,1,*times,tag=1))
            else:out.append(action(spell,1,*times))
            # A cheaper heal does not go while this one only waits for its mana.
            if one.spell.cd and one.spell.cost:
                known={"spellId":1316991,"tag":1} if spell==1316995 else {"spellId":spell}
                guards.append((one.spell.cost,{"or":{"vals":[least("currentMana",{"const":{"val":"%.2f"%one.spell.cost}}),{"not":{"val":{"spellIsReady":{"spellId":known}}}}]+
                    ([{"cmp":{"op":"OpLt","lhs":{"remainingTime":{}},"rhs":{"const":{"val":"%.3fs"%one.least}}}}] if one.least>0 else [])}}))
    if b.talents.innerFocus:
        out.append(action(plan.strong.row.id,1,{"auraIsActive":{"sourceUnit":someone(0),"auraId":{"spellId":14751}}}))
        out.append(action(14751,0))
    lines(plan.fast,fast)
    lines(plan.rich,rich)
    lines(plan.poor)
    return out
def write(path):
    vm=load();ask=vm.eval(PLAN);rows=[]
    for name,(build,how) in cases().items():
        b,p=profile(vm,build,how)
        who,raid,party=player(vm,b,p,how,ask(p))
        rows.append(dict(name=name,n=int(os.environ.get("HEAL_N",3000)),group=how["group"],duration=how["time"],variation=0,player=who,raid=raid,party=party))
    Path(path).write_text(json.dumps(rows),encoding="utf-8")
    print(len(rows),"cases")
# ---- both
NAMES={"10965":"Greater Heal","25314":"Greater Heal","10917":"Flash Heal","10961":"Prayer of Healing","25316":"Prayer of Healing",
    "10927":"Renew","10929":"Renew","25315":"Renew","1240827":"Prayer of Mending","1316991":"Penance","10901":"Power Word: Shield","1328570":"Holy Binding"}
def fold(x):
    """The spells of the reference by the names of DeltaSim."""
    out={}
    for key,a in x["Actions"].items():
        worth=a["Healing"]+a["Shielding"]
        if not worth and not a["Casts"]:continue
        name=NAMES.get(key.split("/")[0],key)
        one=out.setdefault(name,[0,0]);one[0]+=a["Casts"];one[1]+=worth
    return out
def compare(only=None,n=20000):
    vm=load();E=vm.globals().DeltaSimEngine;known=cases();worst=0;bad=[]
    for x in json.loads(REFS.read_text(encoding="utf-8")) if not isinstance(only,list) else only:
        build,how=known[x["Name"]]
        b,p=profile(vm,build,how)
        r=E.Run(p,n,luck("heal",x["Name"]))
        theirs=fold(x);total=x["HPS"]
        if how["group"]==1 and "Holy Binding" in theirs:total-=theirs.pop("Holy Binding")[1]
        error=100*(r.dps/total-1)
        slack=100*(((r.stdev/n**.5)**2+(x["SD"]/x["N"]**.5)**2)**.5)/total
        yield x["Name"],r,theirs,total,error,slack
# The cases of a player who changes nothing, by their last word: what tools/proof.py reads.
USUAL=("15","45","180","300","alone","gear")
def main():
    only=sys.argv[sys.argv.index("--only")+1] if "--only" in sys.argv else None
    rows=[];base={};wrong=[];moved=[];n=int(os.environ.get("DELTASIM_N",3000))
    data=json.loads(REFS.read_text(encoding="utf-8"));known=cases()
    assert len({x["Revision"] for x in data})==1 and [x["Name"] for x in data]==list(known),str(REFS)+" is not that of these cases"
    for name,r,theirs,total,error,slack in compare([x for x in data if only in x["Name"]] if only else data,n):
        build,group,change=name.split(" ",2);group=int(group)
        rows.append(dict(name=name,group=group,error=error));line=""
        if change=="180":base[build,group]=(r.dps,total)
        elif change.split()[-1] not in USUAL and (build,group) in base:
            # What this change alone brings, in per cent of the page that it starts from.
            mine,want=100*(r.dps/base[build,group][0]-1),100*(total/base[build,group][1]-1);moved.append(abs(mine-want));line="   change %+6.2f vs %+6.2f"%(mine,want)
            if abs(want)>=1 and mine*want<=0:wrong.append(name)
        print("%-34s DeltaSim %8.1f  WoWSims %8.1f  %+6.2f %%  (chance %.2f)%s"%(name,r.dps,total,error,slack,line),flush=True)
        if only:
            mine={k:[a.casts,a.dps] for k,a in r.abilities.items()}
            for k in sorted({*mine,*theirs},key=lambda k:-(mine.get(k) or theirs[k])[1]):
                a,o=mine.get(k,(0,0)),theirs.get(k,(0,0))
                if a[1] or o[1] or a[0] or o[0]:print("   %-26s casts %7.2f %7.2f   heals %8.1f %8.1f  %s"%(k,a[0],o[0],a[1],o[1],"%+.2f %%"%(100*(a[1]/o[1]-1)) if o[1] and a[1] else ""))
    size=lambda q:abs(q["error"])
    print("%d cases, %.2f %% on average, the farthest %.2f %% (%s)"%(len(rows),sum(map(size,rows))/len(rows),size(max(rows,key=size)),max(rows,key=size)["name"]))
    if moved:print("%d changes alone, what they bring %.2f %% away on average, %.2f %% at most"%(len(moved),sum(moved)/len(moved),max(moved)))
    far=[(q["name"],round(q["error"],2)) for q in rows if size(q)>KNOWN.get(q["name"],.5)]
    assert not far and not wrong,(far,wrong)
    if "--save" in sys.argv and not only:
        # The other healers keep their lines.
        kept=[q for q in json.loads(RESULTS.read_text(encoding="utf-8")) if q["token"]!=TOKEN]
        mine=[dict(token=TOKEN,label=q["name"],group=q["group"],n=n,error=round(q["error"],3)) for q in rows if q["name"].split()[-1] in USUAL]
        lines=[json.dumps(q) for q in sorted(kept+mine,key=lambda q:q["token"]!="PRIEST.heal")]
        RESULTS.write_text("[\n"+",\n".join(lines)+"\n]\n",encoding="utf-8",newline="\n")
if __name__=="__main__":
    if sys.argv[1:2]==["cases"]:write(sys.argv[2])
    else:main()
