"""The Shaman who heals beside WoWSims Forever: the same comparison and the same words as tests/heal_check.py, with his own cases and his own list.

python tests/heal_shaman.py                 every stored case, --only text, --save for tools/proof.py
python tests/heal_shaman.py cases file      writes the cases for tools/heal_bench.go, whose answer is tests/heal_shaman_refs.json"""
import itertools,sys
from pathlib import Path
import heal_check as C
from heal_check import action,least,someone
C.REFS,C.RESULTS=(Path("tests/heal_shaman_%s.json"%name) for name in ("refs","results"));C.TOKEN,C.RACE="SHAMAN.heal","WindshaperSkyborne"
C.NAMES={"10396":"Healing Wave","25357":"Healing Wave","10395":"Healing Wave (R8)","10468":"Lesser Healing Wave","10623":"Chain Heal","10622":"Chain Heal (R2)","1239243":"Riptide","1239242":"Riptide (R2)","408521":"Riptide (R1)",
    "10463":"Healing Stream Totem","10461":"Healing Stream Totem","10497":"Mana Spring Totem","1325256":"Mana Tide Totem","408510":"Water Shield","16188":"Nature's Swiftness"}
# ---- the cases, as in tests/heal_check.py. The outfits are ours (tools/ours): the reference has none for him.
def cases():
    out={}
    def put(name,**how):out[name]=("riptide",how)
    for group in (1,5):
        for seconds in (15,45,180,300):put("riptide %d %d"%(group,seconds),group=group,time=seconds+.7)
        for seconds in (45,180):put("riptide %d %d alone"%(group,seconds),group=group,time=seconds+.7,raid=False)
        put("riptide %d raid gear"%group,group=group,time=180.7,gear=RAID,ench=BLESSED)
    def one(group,name,**how):put("riptide %d %s"%(group,name),**{**dict(group=group,time=180.7),**how})
    for group in (1,5):
        for name in ("atieshPriest","darkInspiration","moonkinAura","powerInfusions","innervates"):one(group,name,buffs={name:True})
        for name in TALENTS.split():one(group,"without "+name,talents={n:0 for n in name.split("+")})
        for i,name in RELICS.items():one(group,name,gear={18:i})
        for name,gear in SETS.items():one(group,name,gear=gear)
        one(group,"mentalQuickness",talents=dict(mentalQuickness=2,ancestralKnowledge=5))
    # For one person only the party: the reference has somebody else beside him, whom the totem heals as well.
    one(5,"healing stream",options=dict(waterTotem="stream"))
    for race in ("Orc","Troll","Tauren","Dwarf"):one(1,race,race=race)
    one(1,"book",options=dict(bookHealingWave=True))
    for i,name in TRINKETS.items():one(1,name,gear={14:i})
    for name,gear in PIECES.items():one(1,name,gear=gear)
    for i,name in ENCHANTS.items():one(1,name,ench={16:i})
    # Lesser Healing Wave only goes to who has not the talents of Healing Wave.
    for i,name in {0:"no totem",23005:"Totem of Flowing Water",279249:"Totem of Urgency"}.items():one(1,name+", quick",gear={18:i},talents=dict(improvedHealingWave=0,healingWay=0,purification=0),time=45.7)
    return out
TALENTS="riptide manaTideTotem waterShield naturesSwiftness tidalFocus tidalMastery purification healingWay improvedHealingWave restorativeTotems mindfulness totemicFocus riptide+manaTideTotem+waterShield"
RELICS={0:"no totem",272431:"Tidal Totem",249398:"Polished Driftwood Icon",23200:"Totem of Sustaining"}
TRINKETS={**{i:n for i,n in C.TRINKETS.items() if i!=19958},19344:"Natural Alignment Crystal"}
PIECES={"Tidebringer's Claw":{16:280605},"Vision of Voodress":{2:19609},"Thornrot Treads":{8:278238}}
SETS={"Spiritcaller":{1:280951,3:273938,5:280950,10:273937,7:273936,8:273939},"Stormcaller":{1:21372,3:21376,5:21374,7:21375,8:21373},"Five Thunders":{1:227013,3:227011,5:227016,9:227009,10:227014,6:227010},
    "Elements":{1:16667,3:16669,5:16666,9:16671,10:16672,6:16673},"Earthshatterer":{1:22466,3:22467,5:22464,9:22471,10:22469,6:22470,7:22465,8:22468}}
RAID={1:278914,2:278913,3:278481,5:278422,6:278392,7:278967,8:278522,9:278257,10:278947,11:278498,12:278519,15:278317,16:278223,17:279262,18:272431}
BLESSED={1:1509,2:8219,5:1893,7:1509,9:2566,16:2505,17:1890}
ENCHANTS={7941:"Grand Arcanist",8216:"Insight",8217:"Revelation"}
C.KNOWN,C.SIGN={},.5
C.cases=cases
C.spec=lambda how:{"class":"ClassShaman","restorationShaman":{"options":{"classOptions":{}}}}
priest=C.load
def load():
    vm=priest("SHAMAN.restoration")
    # Four pieces of the Earthshatterer raise Mana Spring by a quarter in the text and in the row of their spell; in that revision nothing reads it
    # (its totem gives the 12 mana of the talent alone). The comparison follows it, the addon does not.
    vm.execute("DeltaSimCasters.class.auras.springSet.e[1]=0")
    return vm
C.load=load
# ---- his list in the language of WoWSims (own.list, ShamanHeal.lua)
WAVE,EIGHT,CHAIN,SHORT,SHIELD,SPRING,STREAM,TIDE,CALM=10396,10395,10623,10622,408510,10497,10463,1325256,16188
def off(value):return {"not":{"val":value}}
def both(*vals):return {"and":{"vals":list(vals)}} if len(vals)>1 else vals[0]
def either(*vals):return {"or":{"vals":list(vals)}} if len(vals)>1 else vals[0]
def number(x):return {"const":{"val":"%.6f"%x}}
def seconds(x):return {"const":{"val":"%.3fs"%x}}
def compare(op,a,b):return {"cmp":{"op":"Op"+op,"lhs":a,"rhs":b}}
def math(op,a,b):return {"math":{"op":"Op"+op,"lhs":a,"rhs":b}}
def until(x):return least("remainingTime",seconds(x))
def lasts(spell,who,x):return compare("Gt",{"auraRemainingTime":{"sourceUnit":someone(who),"auraId":{"spellId":spell}}},seconds(x))
RIPTIDES=(1239243,1239242,408521)
EASE,LATE,EBB=.8,15,1452
def apl(b,p,how,plan,db):
    T=b.talents;group=how["group"];out=[{"action":{"autocastOtherCooldowns":{}}}]
    # What he has and what will still come back before the end: each thing that gives mana, as often as it can still be used.
    have={"currentMana":{}};waiting=[]
    ids={**{db.consumes[i].name:{"itemId":i} for i in b.consumes},**{db["items"][i].name:{"itemId":i} for i in b.gear.values() if i}}
    def again(have,what,gives,every):
        for n in range(int(how["time"]//every)+1):
            # One when it is back in time, zero otherwise: that language does not count with yes and no.
            early=math("Div",math("Sub",{"remainingTime":{}},math("Add",{"spellTimeToReady":{"spellId":what}},seconds(LATE+n*every))),seconds(.001))
            have=math("Add",have,math("Mul",number(gives),{"max":{"vals":[number(0),{"min":{"vals":[number(1),early]}}]}}))
        return have
    for i,one in plan.springs.items():
        if isinstance(i,int):
            what=ids[one.name];have=again(have,what,one.gives,max(one.m.cd or 0,one.m.categoryCd or 0,1));waiting.append({"spellIsReady":{"spellId":what}})
    need=math("Mul",{"remainingTime":{}},number(plan.pace));dry=compare("Lt",have,need)
    if T.manaTideTotem:have=again(have,{"spellId":TIDE},EBB,300)
    ease=compare("Ge",have,need);count=off(ease)
    if T.manaTideTotem:out.append(action(TIDE,0,dry,*map(off,waiting),until(13),compare("Ge",math("Sub",{"maxMana":{}},{"currentMana":{}}),number(EBB))))
    out.append(action(STREAM if b.options.waterTotem=="stream" else SPRING,0,compare("Le",{"totemRemainingTime":{"totemType":"Water"}},seconds(0)),until(30)))
    if T.waterShield:out.append(action(SHIELD,0,count,until(10),{"auraIsInactive":{"sourceUnit":someone(0),"auraId":{"spellId":SHIELD}}}))
    strong,low=plan.strong.row.id,plan.low.row.id
    chained=2.5-.1*(T.purification or 0)-(.4 if (p.sets[501] or 0)>=5 else 0);tide=bool(T.riptide)
    people=(1,2,3) if group>1 else (1,)
    under=lambda i:either(*(lasts(r,i,chained) for r in RIPTIDES))
    def ways(spell):
        """Chain Heal goes to somebody whose Riptide is still there when it lands."""
        return [(i,[under(i)]) for i in people]+[(1,[])] if spell in (CHAIN,SHORT) and tide else [(1,[])]
    if T.naturesSwiftness:
        for one in (plan.strong,plan.low):
            for i,when in ways(one.row.id):
                afford=least("currentMana",number(one.cost))
                out.append({"action":{"condition":both(ease,afford,*when,{"spellIsReady":{"spellId":{"spellId":CALM}}}),"strictSequence":{"actions":[action(CALM,0)["action"],action(one.row.id,i)["action"]]}}})
    def wash(one,*when):
        spell=one.row.id
        for i in people:out.append(action(spell,i,until(9),*when,{"auraIsInactive":{"sourceUnit":someone(i),"auraId":{"spellId":spell}}}))
    if tide:
        wash(plan.waves[1],count)
        if group==1:wash(plan.waves[2],count)
        if plan.surge:wash(plan.wave,ease)
        elif strong==CHAIN:wash(plan.wave,ease,*(off(under(i)) for i in people))
    for spell,when in ((strong,[ease]),(low,[])):out.extend(action(spell,i,*when,*more) for i,more in ways(spell))
    return out
C.apl=apl
plain=C.player
def player(vm,b,p,how,plan):
    """His shield and his totem are up before the fight begins."""
    who,raid,party=plain(vm,b,p,how,plan)
    before=[(SHIELD,"-2.5s")] if b.talents.waterShield else []
    before.append((STREAM if b.options.waterTotem=="stream" else SPRING,"-1s"))
    who["rotation"]["prepullActions"]=[{"action":{"castSpell":{"spellId":{"spellId":i}}},"doAtValue":{"const":{"val":at}}} for i,at in before]
    who["profession1"]="Leatherworking"
    return who,raid,party
C.player=player
if __name__=="__main__":
    if sys.argv[1:2]==["cases"]:C.write(sys.argv[2])
    else:C.main()
