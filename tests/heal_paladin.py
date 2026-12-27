"""The Paladin who heals beside WoWSims Forever: the same comparison and the same words as tests/heal_check.py, with his own cases and his own list.

python tests/heal_paladin.py                 every stored case, --only text, --save for tools/proof.py
python tests/heal_paladin.py cases file      writes the cases for tools/heal_bench.go, whose answer is tests/heal_paladin_refs.json"""
import itertools,sys
from pathlib import Path
import heal_check as C
from heal_check import action,least,someone
C.REFS,C.RESULTS=(Path("tests/heal_paladin_%s.json"%name) for name in ("refs","results"));C.TOKEN,C.RACE="PALADIN.heal","Human"
C.NAMES={"10329":"Holy Light","25292":"Holy Light","19943":"Flash of Light","19942":"Flash of Light (R5)","25903":"Holy Shock","1311595":"Light's Vigil","1311596":"Light's Vigil","20216":"Divine Favor","1328548":"Oath of Light"}
# ---- the cases, as in tests/heal_check.py
def cases():
    out={}
    def put(name,**how):out[name]=("holy",how)
    for group in (1,5):
        for seconds in (15,45,180,300):put("holy %d %d"%(group,seconds),group=group,time=seconds+.7)
        for seconds in (45,180):put("holy %d %d alone"%(group,seconds),group=group,time=seconds+.7,raid=False)
        put("holy %d raid gear"%group,group=group,time=180.7,gear=RAID)
    def one(name,**how):put("holy 1 "+name,**{**dict(group=1,time=180.7),**how})
    for name in ("atieshPriest","manaTideTotems","darkInspiration","moonkinAura","powerInfusions","innervates"):one(name,buffs={name:True})
    for name in TALENTS.split():one("without "+name,talents={n:0 for n in name.split("+")})
    one("benediction",talents=dict(benediction=5));one("conviction",talents=dict(conviction=3));one("half the talents",talents=dict(illumination=3,infusionOfLight=1,healingLight=1,holyPower=2,reverence=1))
    for race in ("Dwarf","Undead"):one(race,race=race)
    one("book",options=dict(bookHolyLight=True))
    for i,name in TRINKETS.items():one(name,gear={14:i})
    for i,name in RELICS.items():one(name,gear={18:i})
    for name,gear in PIECES.items():one(name,gear=gear)
    for i,name in ENCHANTS.items():one(name,ench={16:i})
    for name,gear in SETS.items():one(name,gear=gear)
    return out
TALENTS="divineIntellect reverence healingLight divineFavor illumination infusionOfLight oathOfLight boundlessLight oathOfLight+boundlessLight holyPower lightsVigil holyShock+boundlessLight+lightsVigil"
TRINKETS={**{i:n for i,n in C.TRINKETS.items() if i!=19958},19343:"Scrolls of Blinding Light",19952:"Gri'lek's Charm",20512:"Sanctified Orb"}
RELICS={0:"no libram",23006:"Libram of Light",228175:"Libram of Holy Alacrity",279248:"Libram of Infusion"}
PIECES={"Flash gloves":{10:273329},"Thornrot Treads":{8:278238},"Gathering Flame":{7:278970}}
SETS={"Lightforge":{10:16724,1:16727,3:16729,5:16726,6:16723},"Soulforge":{10:226975,1:226976,3:226969,5:226973},"Justice":{10:273913,1:280936,3:273914,5:280934,7:273912},
    "Freethinker":{2:19588,5:19825,6:19826},"Green Dragon Mail":{10:20296,5:15045,7:15046}}
RAID={1:22428,2:23058,3:22429,15:21583,5:21663,9:21604,10:22426,6:21582,7:21667,8:22430,11:23066,12:19382,13:19395,14:23047,16:21839,17:21610,18:23006}
ENCHANTS={7941:"Grand Arcanist",8216:"Insight",8217:"Revelation"}
C.KNOWN={}
C.cases=cases
C.spec=lambda how:{"class":"ClassPaladin","holyPaladin":{"options":{"classOptions":{}}}}
priest=C.load
def load():
    vm=priest("PALADIN.holy")
    return vm
C.load=load
# ---- his list in the language of WoWSims (own.list, PaladinHeal.lua)
EASE,EARLY,PLENTY,SHORT,REST=1.25,.85,3,.5,.1
def on(spell,who=0):return {"auraIsActive":{"sourceUnit":someone(who),"auraId":{"spellId":spell}}}
def off(value):return {"not":{"val":value}}
def ready(spell):return {"spellIsReady":{"spellId":{"spellId":spell}}}
def both(*vals):return {"and":{"vals":list(vals)}}
def either(*vals):return {"or":{"vals":list(vals)}}
def number(x):return {"const":{"val":"%.6f"%x}}
def math(op,a,b):return {"math":{"op":"Op"+op,"lhs":a,"rhs":b}}
def compare(op,a,b):return {"cmp":{"op":"Op"+op,"lhs":a,"rhs":b}}
def apl(b,p,how,plan,db):
    T=b.talents;out=[{"action":{"autocastOtherCooldowns":{}}}]
    ids={**{db.consumes[i].name:{"itemId":i} for i in b.consumes},**{db["items"][i].name:{"itemId":i} for i in b.gear.values() if i}}
    springs=[(one,{"spellIsReady":{"spellId":ids[one.name]}}) for i,one in plan.springs.items() if isinstance(i,int)]
    LIGHT,FLASH,LOW,SHOCK,VIGIL,FAVOR,INFUSED,VIGILED=25292 if b.options.bookHolyLight else 10329,19943,19942,25903,1311595,20216,437063,1311597
    # His mana, what waits for him counted: one line for each spring that is ready or not.
    def mana(test):
        """test(more): a condition on his mana with `more` points beside it."""
        return either(*[both(test(sum(one.gives for one,_ in some)),*[x for _,x in some]) for n in range(len(springs)+1) for some in itertools.combinations(springs,n)])
    def rate(times):
        """What he can spend each second until the end is worth so many times the chain of his low rank."""
        need=times*plan.need-plan.regen
        return mana(lambda more:compare("Ge",math("Add",{"currentMana":{}},number(more)),math("Mul",{"remainingTime":{}},number(need))))
    def ahead(share):return compare("Ge",{"currentManaPercent":{}},math("Add",{"remainingTimePercent":{}},number(share)))
    waits=either(*[x for _,x in springs]) if springs else None
    again=[both(x,compare("Gt",{"remainingTime":{}},{"const":{"val":"%gs"%max(one.m.cd or 0,one.m.categoryCd or 0)}})) for one,x in springs]
    easy=either(rate(EASE),both(rate(EARLY),either(*again))) if springs else rate(EASE)
    infusion=(T.infusionOfLight or 0)>0;shock=bool(T.holyShock);calls=[ahead(REST),easy]+([waits] if waits else []) # what ends a rest
    if T.divineFavor:
        # The heal that he keeps it for follows at once: without a sequence the reference would first cast the heal that it had chosen before.
        def then(spell,*when):return {"action":{"condition":both(rich,*when),"strictSequence":{"actions":[action(FAVOR,0)["action"],action(spell,1)["action"]]}}}
        price=math("Add",*[{"spellCurrentCost":{"spellId":{"spellId":i}}} for i in (LIGHT,FAVOR)])
        rich=mana(lambda more:compare("Ge",math("Add",{"currentMana":{}},number(more)),price))
        quick=[on(INFUSED)] if infusion else []
        out.append(then(LIGHT,*quick));calls.append(both(rich,ready(FAVOR),*quick))
        if infusion and shock:out.append(then(SHOCK,easy,ready(SHOCK)))
    if shock and T.lightsVigil and how["group"]>1:
        out.append(action(SHOCK,1,on(VIGILED,1)))
        out.append(action(VIGIL,1,rate(PLENTY),off(on(VIGILED,1)),least("remainingTime",{"const":{"val":"2s"}}),compare("Le",{"spellTimeToReady":{"spellId":{"spellId":SHOCK}}},{"const":{"val":"1.5s"}})))
    if infusion:out.append(action(LIGHT,1,easy,on(INFUSED)))
    if shock:out.append(action(SHOCK,1,easy))
    out.append(action(FLASH if infusion else LIGHT,1,easy))
    # The reference looks through its list as soon as a cast begins: it would decide to rest one heal too early. Short of the mana of one heal,
    # he only waits for that mana.
    goes=either(rate(SHORT),ahead(0),*([waits] if waits else []))
    out.append(action(LOW,1,goes))
    over=[{"gcdIsReady":{}},*(off({"spellIsCasting":{"spellId":{"spellId":i}}}) for i in (LOW,LIGHT,FLASH))]
    out.append({"action":{"condition":both(*over,off(goes)),"waitUntil":{"condition":either(*calls)}}})
    return out
C.apl=apl
plain=C.player
def player(vm,b,p,how,plan):
    """His Oath of Light is on who takes the blows before the fight begins, as in the page of the reference."""
    who,raid,party=plain(vm,b,p,how,plan)
    if b.talents.oathOfLight:who["rotation"]["prepullActions"]=[{"action":{"castSpell":{"spellId":{"spellId":1328548},"target":someone(1)}},"doAtValue":{"const":{"val":"-2s"}}}]
    return who,raid,party
C.player=player
if __name__=="__main__":
    if sys.argv[1:2]==["cases"]:C.write(sys.argv[2])
    else:C.main()
