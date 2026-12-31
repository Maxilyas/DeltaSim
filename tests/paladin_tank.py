"""The Protection Paladin: what takes the blows for him, what his spells threaten, and what mana leaves him.

    python tests/paladin_tank.py                  everything
    python tests/paladin_tank.py blows threat     only these

The rules are read as in tests/tank.py, on fights whose luck is fixed, and what every tank shares is asked of him too. The place in the
reference is beside each rule (sim/paladin/). How close whole fights are to WoWSims is measured by tests/tank_check.py."""
import sys
import modules,tank,warrior
from tank import beside,blow,near
BLADE,SHIELD=tank.BLADE,tank.SHIELD
HOLY=("Seal of Fury","Judgement of Fury","Seal of Righteousness","Judgement of Righteousness","Holy Strike","Holy Shield","Shieldsworn","Consecration","Retribution Aura")
FOLLOW=r"""
local run=DeltaSimEngine.Run
function DeltaSimEngine.Run(...)
 local e=DeltaSimEngine.trace
 if e then
  e.spend=function(t,mana) LOG[#LOG+1]=string.format("spend|%.6f|%.4f",t,mana) end
  e.attack=function(t,name,mode,amount) LOG[#LOG+1]=string.format("attack|%.6f|%s|%.6f",t,name,amount or 0) end
 end
 return run(...)
end
"""
def load():
    if not warrior.VM or warrior.VM[0].globals().DeltaSimClasses.active.key!="PALADIN":
        vm=modules.load("PALADIN.tank");vm.execute(warrior.SETUP,name="tests/warrior.py");vm.execute(FOLLOW,name="follow");warrior.VM[:]=[vm]
        vm.execute('DeltaSimCatalog.items[%d]={name="Shield",kind=13,hand=3,wt="Shield",stats={blockv=100,armorValue=3000},ilvl=60,q=3,phase=1}'%SHIELD)
    return warrior.VM[0]
class Fight(warrior.Fight):
    """A Paladin with a weapon, a shield, and none of the judgements of the others."""
    def __init__(self,talents=None,shield=True,**more):
        load();options=dict(dict(noCrusader=True),**more.pop("options",{}))
        super().__init__("tank",talents or {},(BLADE,SHIELD) if shield else (BLADE,),options=options,**more)
        rows=[x.split("|") for x in self.vm.globals().LOG.values()]
        self.paid=[(float(x[1]),float(x[2])) for x in rows if x[0]=="spend"]
        self.blows=[(float(x[1]),x[2],float(x[3])) for x in rows if x[0]=="attack"]
    def amounts(self,name):return [a for _,n,a in self.blows if n==name]
    def at(self,name):return [t for t,n,_ in self.blows if n==name]
    def spent(self,cost):return [t for t,mana in self.paid if abs(mana-cost)<1e-3]
# Every blow of the boss is blocked, but by a Paladin whose shield lets it through.
BLOCKED={"foe hit":.2}
# The armor of his Agility, 65, and what it dodges: he starts from seven tenths of a point (base_stats_auto_gen.go).
AGILITY=65;ARMOR,DODGE=2*AGILITY,.7+.0506*AGILITY-.6
def takes(f,**table):near(beside(f,"taken"),blow(**{**dict(armor=ARMOR,dodge=DODGE,taken=1),**table})*round(f.seconds/tank.EVERY)/f.seconds,table)
def blows():
    # Without a stance: he takes the whole of it, four per cent less a point of his Righteous Fury (talents_protection.go).
    takes(Fight(shield=False));takes(Fight(dict(improvedRighteousFury=3),shield=False),taken=.88)
    d=.04*4*5;takes(Fight(dict(anticipation=5),shield=False),miss=4.4+d,dodge=DODGE+d,parry=4.4+d,crit=5.6-d)
    takes(Fight(dict(deflection=5),shield=False),parry=9.4)
    # Toughness raises the armor of his pieces, not that of his Agility. His shield takes a twentieth of his Strength less one, and its value.
    # The Seal of Fury would absorb what it deals (seal_of_fury.go): last.
    value=int(105/20-1+100);plain=dict(options=dict(seal="righteous"))
    takes(Fight(seconds=3,**plain),armor=ARMOR+3000,block=4.4,value=value);takes(Fight(dict(toughness=5),seconds=3,**plain),armor=ARMOR+3300,block=4.4,value=value)
    # Holy Shield: thirty points of block. It comes after his seal and his Consecration, the first blow does not wait for it. Its relic:
    # three tenths more value meanwhile (item_librams.go).
    met=lambda block,value:blow(armor=ARMOR+3000,dodge=DODGE,taken=1,block=block,value=value)
    for gear,most in (({},value),({18:279247},int((105/20-1+100)*1.3))):
        near(6*beside(Fight(dict(holyShield=1),seconds=6,rolls=BLOCKED,gear=gear,**plain),"taken"),met(4.4,value)+met(34.4,most),gear)
    near(beside(Fight(seconds=3,**plain),"taken")*3-beside(Fight(seconds=3),"taken")*3,29*4365/4763,"what one Seal of Fury deals, less the health of three levels, and absorbs")
    print("Blows of the boss on a Paladin: Righteous Fury, defense, armor, his shield, Holy Shield, its relic OK")
def techniques():
    """What he casts, what it costs and when it comes back (holy_shield.go, seal_of_fury.go, judgement.go, holy_strike.go)."""
    f=Fight(dict(holyShield=1),rolls=BLOCKED)
    assert set(f.amounts("Holy Shield"))=={181},set(f.amounts("Holy Shield"))
    casts=f.spent(240);assert len(casts)>=2 and min(b-a for a,b in zip(casts,casts[1:]))>=10-1e-6,casts
    # Four charges a cast, one a block: the boss strikes every three seconds, so that ten seconds end before the fourth.
    assert all(sum(a<=t<a+10 for t in f.at("Holy Shield"))<=4 for a in casts) and len(f.at("Holy Shield"))<=4*len(casts)
    near(f.amounts("Judgement of Fury")[0],125.32+11.48/2,"Judgement of Fury")
    near(f.amounts("Seal of Fury")[0],29,"Seal of Fury, on each blow that lands")
    near(Fight(dict(improvedSeals=5)).amounts("Seal of Fury")[0],29*1.15,"Improved Seals")
    judged=f.at("Judgement of Fury");assert min(b-a for a,b in zip(judged,judged[1:]))>=10-1e-6
    # Without a shield neither Holy Shield nor what the shield strikes with.
    assert not Fight(dict(holyShield=1,shieldsworn=1),shield=False).amounts("Holy Shield")
    # Shieldsworn: Holy Strike comes back after six seconds instead of ten, and strikes once more while Holy Shield is up.
    s,plain=Fight(dict(holyShield=1,shieldsworn=1),rolls={"foe hit":.9}),Fight(dict(holyShield=1),rolls={"foe hit":.9})
    gaps=lambda f:min(b-a for a,b in zip(f.at("Holy Strike"),f.at("Holy Strike")[1:]))
    assert 6-1e-6<=gaps(s)<10<=gaps(plain)+1e-6,(gaps(s),gaps(plain))
    assert s.amounts("Shieldsworn") and set(s.amounts("Shieldsworn"))=={181} and not plain.amounts("Shieldsworn")
    # The other seal, and what he leaves out.
    r=Fight(options=dict(seal="righteous"));assert r.amounts("Judgement of Righteousness") and not r.amounts("Judgement of Fury")
    assert Fight().amounts("Consecration") and not Fight(options=dict(noConsecration=True)).amounts("Consecration")
    print("Techniques of a Paladin: damage, cost and cooldown, four charges, Shieldsworn, the seals OK")
def threat():
    """1.8 times the damage, and 1.9 times more for what is Holy; Holy Shield and Shieldsworn a fifth more (righteous_fury.go, holy_shield.go)."""
    def total(f,creed=0):
        dealt=lambda name:(lambda a:a.dps*f.seconds if a else 0)(f.r.abilities[name])
        return 1.8*(beside(f,"damage")*f.seconds+.9*sum(map(dealt,HOLY))+1.9*(.2*(dealt("Holy Shield")+dealt("Shieldsworn"))+.1*creed*dealt("Holy Strike")))
    for talents,creed in (({},0),(dict(holyShield=1),0),(dict(holyShield=1,shieldsworn=1),0),(dict(holyShield=1,shieldsworn=1,ironCreed=3),3)):
        f=Fight(talents,rolls=BLOCKED);near(beside(f,"threat")*f.seconds,total(f,creed),talents)
    # The mana that a drink, a rune or a judgement of the others gives him is threat too, half a point each, when it fits in the bar.
    f=Fight(dict(holyShield=1),rolls=dict(BLOCKED,wisdom=.1),buffs=("judgementOfWisdom",),seconds=120)
    assert beside(f,"threat")*f.seconds>total(f)+.5*59*10
    print("Threat of a Paladin: Righteous Fury, what is Holy, Holy Shield, Shieldsworn, Iron Creed, the mana he is given OK")
def mana():
    """Mana bounds his threat: alone he spends what he has, and more of it is more Consecrations."""
    vm=load();g=vm.globals();E=g.DeltaSimEngine
    def runs(more,**target):
        p=tank.outfit(vm,{},aim="threat",**target)[0];p.duration=180;p.mana+=more;return E.Run(p,60,3)
    poor,rich=runs(0),runs(20000)
    casts=[r.abilities["Consecration"].casts for r in (poor,rich)]
    assert casts[1]>=casts[0] and rich.dps>1.02*poor.dps,(casts,poor.dps,rich.dps)
    print("Mana of a Paladin: a full bar without end is worth %.0f %% more threat OK"%(100*rich.dps/poor.dps-100))
def sets():
    """What his sets, his relics and a breastplate give him (item_sets.go, item_librams.go, items_armor.go)."""
    vm=load();g=vm.globals();D=g.DeltaSimClasses.active.combat
    whole,bare=tank.outfit(vm,{3:273918,7:273916,8:273919,10:273917})[0],tank.outfit(vm,{3:273918,7:273916,8:273919})[0]
    hands=g.DeltaSimCatalog["items"][273917].stats;worn=g.DeltaSimCatalog["items"][g.DeltaSimClasses.active.builds[next(i for i,b in g.DeltaSimClasses.active.builds.items() if b.role=="tank")].gear[10]].stats
    near(whole.expertise-bare.expertise,1.2+((hands.er or 0)-(worn.er or 0))/10+(hands.exp or 0)-(worn.exp or 0),"Justice Battleplate: 1.2 % of expertise with four pieces")
    # What is played is read, what is not is said, what is worth nothing for him stays quiet.
    for id,n,text in ((506,3,"100 points de mana"),(2107,5,"Horion sacré"),(2108,2,True),(2108,5,None),(188,5,"Courroux"),(124,3,"70 dégâts des sorts"),(163,4,"non comptés"),(528,4,"non comptée")):
        said=D.step(id,n);assert said==text or text and text is not True and isinstance(said,str) and text in said,(id,n,said)
    assert "non comptée" in tank.outfit(vm,{1:22428,3:22429,5:22425,7:22427})[1]
    # Those who strike read none of it.
    now=g.DeltaSim.roles.now;g.DeltaSim.roles.now=g.DeltaSim.roles.find("retribution")
    assert D.step(124,3) is None and D.outfits()[2108] is None;g.DeltaSim.roles.now=now
    print("Sets and relics of a Paladin who holds: played, said, or worth nothing OK")
def shared():
    """What tests/tank.py asks of every tank."""
    load();tank.answer();tank.safe();tank.coverage()
def screens():tank.screens("PALADIN")
RULES=("blows","techniques","threat","mana","sets","shared")
def rules(*names):
    for name in names or RULES:globals()[name]()
if __name__=="__main__":
    import parallel
    names=[a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".zip")]
    if names and all(n in RULES for n in names):rules(*names)
    else:
        parallel.run("paladin_tank",[j for j in (("rules",()),("screens",())) if not names or j[0] in names])
        print("Paladin tank OK")
