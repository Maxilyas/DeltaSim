"""The Druid who holds as a bear: what takes the blows for him, what his techniques deal and threaten, where his rage comes from, and what
changes when he becomes a cat or a caster.

    python tests/druid_tank.py                  everything
    python tests/druid_tank.py blows rage       only these

The rules are read as in tests/tank.py, on fights whose luck is fixed, and what every tank shares is asked of him too. The place in the
reference is beside each rule (sim/druid/, sim/druid/feralbear/). How close whole fights are to WoWSims is measured by tests/tank_check.py."""
import sys
import modules,tank,warrior,cat
from tank import beside,blow,near
def load():
    if not cat.VM or cat.VM[0].globals().DeltaSim.roles.now.key!="bear":
        vm=modules.load("DRUID.tank");vm.execute(cat.SETUP,name="tests/cat.py");cat.VM[:]=[vm];warrior.VM[:]=[vm]
    return cat.VM[0]
class Fight(cat.Fight):
    """A bear with a staff made for the test. Nobody helps him, and he leaves what a group could do for him."""
    def __init__(self,talents=None,**more):
        load();options=dict(dict(noFaerie=True,noRoar=True,noEnrage=True),**more.pop("options",{}))
        super().__init__(talents or {},options=options,target=dict(dict(curseOfRecklessness=None),**more.pop("target",{})),**more)
        rows=[x.split("|") for x in self.vm.globals().LOG.values()]
        # Time, technique, rage before and after.
        self.presses=[(float(x[1]),x[2],float(x[4]),float(x[5])) for x in rows if x[0]=="press" and x[3]=="true"]
        self.seconds=self.p.duration
    def times(self,name):return [q[0] for q in self.presses if q[1]==name]
    def costs(self,name):return {round(q[2]-q[3],3) for q in self.presses if q[1]==name}
    def total(self,name):
        a=self.r.abilities[name];return a.dps*self.seconds if a else 0
    def torn(self):
        """What the ticks of Lacerate deal: fifteen a stack, every three seconds, five stacks at most (lacerate.go)."""
        tears=self.times("Lacerate");return sum(15*min(5,sum(t<tears[0]+3*k-1e-6 for t in tears)) for k in range(1,self["Lacerate"].ticks+1)) if tears else 0
# A naked Tauren: 55 Agility make 2.75 points of dodge and 110 armor. He starts from nine tenths of a point, less the six of three levels
# (base_stats.go, target.go), and never parries nor blocks. 300 attack power: 70 Strength, and 180 of the form, less twenty (forms.go).
ARMOR,DODGE,HIDE,AP=110,.9+2.75-.6,4.6,300
PAW=125+AP/14*2.5
def takes(f,**table):near(beside(f,"taken"),blow(**{**dict(armor=ARMOR,dodge=DODGE,parry=0,taken=1),**table})*round(f.seconds/tank.EVERY)/f.seconds,table)
def blows():
    """What the boss takes from him: his hide, his talents, his shout (forms.go, talents_feral_combat.go, demoralizing_roar.go)."""
    takes(Fight())
    # Dire Bear Form multiplies the armor of the pieces, not that of his Agility. Thick Hide adds sixty points a rank to it.
    vm=load();chest=vm.table_from(dict(name="Hide",kind=5,arm=2,stats=vm.table_from(dict(armorValue=1000)),ilvl=60,q=3,phase=1))
    vm.globals().DeltaSimCatalog["items"][990010]=chest
    takes(Fight(gear={5:990010}),armor=ARMOR+1000*HIDE)
    takes(Fight(dict(thickHide=3),gear={5:990010}),armor=ARMOR+1180*HIDE)
    takes(Fight(dict(naturalReaction=5)),dodge=DODGE+10)
    takes(Fight(dict(feralSwiftness=2)),dodge=DODGE+4)
    # The armor of a drink is not that of a piece.
    takes(Fight(consumes=(13445,)),firm=450)
    # No armor stops more than three quarters of a blow: from 17265 on, more of it is worth nothing (spell_resistances.go).
    thick=lambda n:(chest.stats.__setitem__("armorValue",n),beside(Fight(gear={5:990010}),"taken"))[1]
    assert thick(4000)==thick(9000)<thick(3600);vm.globals().DeltaSimCatalog["items"][990010]=None
    # His roar takes 205 attack power from the boss, for thirty seconds. He leaves it to whoever takes as much.
    f=Fight(options=dict(noRoar=False),seconds=70);roars=f.times("Demoralizing Roar");assert len(roars)==3 and all(b-a>=30-1e-6 for a,b in zip(roars,roars[1:])) and f.costs("Demoralizing Roar")=={10},roars
    weak,whole=(blow(armor=ARMOR,dodge=DODGE,parry=0,taken=1,attack=321.4*1.05-n) for n in (205,0))
    assert weak<beside(f,"taken")*3<weak+.2*(whole-weak),(weak,beside(f,"taken")*3,whole)
    assert not Fight(options=dict(noRoar=False),target=dict(vindication=True)).times("Demoralizing Roar")
    print("Blows of the boss on a bear: his hide, Thick Hide, three talents of dodge, a drink, three quarters at most, his roar OK")
def techniques():
    """What each one deals, costs, and when it comes back (maul.go, swipe.go, primal_bite.go, lacerate.go, faerie_fire.go)."""
    near(Fight(rolls={"foe hit":.01,"mh hit":.8}).hit("Paw"),PAW,"a blow of the paw");f=Fight(dict(primalBite=1));near(f.hit("Maul"),PAW+128,"Maul, 128 more")
    near(f.hit("Primal Bite"),PAW+77,"Primal Bite, 77 more");near(f.hit("Swipe"),83+.03*AP,"Swipe, 83 and 3 % of the attack power")
    assert f.costs("Maul")=={15} and f.costs("Swipe")=={20} and f.costs("Primal Bite")=={20},f.presses
    gaps=[b-a for a,b in zip(f.times("Primal Bite"),f.times("Primal Bite")[1:])];assert gaps and min(gaps)>=6-1e-6,gaps
    swings=len(f.times("Maul"))+f["Paw"].casts;assert swings==23,(swings,"Maul takes the place of a swing")
    # Lacerate: a fifth of a blow for each stack, five at most, then fifteen for each one every three seconds.
    f=Fight(dict(lacerate=1));tears=f.times("Lacerate");assert f.costs("Lacerate")=={15}
    assert f["Lacerate"].ticks==int((60-tears[0])/3+1e-9),(f["Lacerate"].ticks,tears)
    near(f.total("Lacerate"),PAW*.2*sum(min(5,k) for k in range(1,len(tears)+1))+f.torn(),"Lacerate: its stacks and its ticks")
    # Three enemies: Swipe reaches them, and he only bleeds the first one until five stacks lie on it.
    f=Fight(dict(lacerate=1),target=dict(count=3));assert f["Swipe"].hits==3*f["Swipe"].casts>30,f["Swipe"].hits
    assert len(f.times("Lacerate"))<len(tears)
    # Rend and Tear, enemy by enemy: the first Lacerate finds no bleed, and Swipe finds one on the first enemy alone, unless somebody else bleeds them
    # (feral.go, targetIsBleeding).
    open_=dict(lacerate=1,rendAndTear=5);f=Fight(open_);n=len(f.times("Lacerate"))
    near(f.total("Lacerate"),PAW*.2*(1+1.15*sum(min(5,k) for k in range(2,n+1)))+1.15*f.torn(),"the first Lacerate opens the bleed")
    for options,most in ((dict(),3.15),(dict(bleeding=True),3.45)):
        f=Fight(open_,options=options,target=dict(count=3));near(f.total("Swipe"),f["Swipe"].casts*most*(83+.03*AP),options)
    # Windfury Totem strikes the enemy whose blow called it, and his Faerie Fire is on the first one alone (drivers.go).
    far=dict(rolls={"mh hit":.001,"Maul hit":.001,"wind":.15},options=dict(noFaerie=False),buffs=("windfuryTotem",),seconds=30)
    first,second=(Fight(rolls=dict(far["rolls"],**{"Swipe hit":u}),target=dict(count=n,armor=2000),**{k:v for k,v in far.items() if k!="rolls"}).hit("Windfury Totem") for u,n in ((.9,1),(.001,3)))
    near(second/first,(5500+2000-505)/(5500+2000),"the strike of the totem on the second enemy")
    # A target that cannot bleed, and a habit.
    for options in (dict(bloodless=True),dict(noLacerate=True)):
        dry=Fight(dict(lacerate=1),options=options);assert not dry.times("Lacerate") and dry.times("Swipe"),options
    # Faerie Fire: free, six seconds, and only when it is missing.
    f=Fight(options=dict(noFaerie=False),seconds=90);lit=f.times("Faerie Fire");assert len(lit)==3 and lit[1]-lit[0]>=40-1e-6 and f.costs("Faerie Fire")=={0},lit
    assert not Fight(options=dict(noFaerie=False),target=dict(faerieFire=True)).times("Faerie Fire")
    # The talents.
    near(Fight(dict(savageFury=2)).hit("Maul"),1.1*(PAW+128),"Savage Fury");near(Fight(dict(feralInstinct=3)).hit("Swipe"),1.3*(83+.03*AP),"Feral Instinct")
    assert Fight(dict(ferocity=5)).costs("Maul")=={10} and Fight(dict(lacerate=1,shreddingAttacks=3)).costs("Lacerate")=={12}
    print("Techniques of a bear: damage, cost and cooldown, the stacks of Lacerate, three enemies, a target without blood, four talents OK")
def rage():
    """Where his rage comes from (rage.go, forms.go, enrage.go, feral_charge.go, talents_feral_combat.go)."""
    # Four and a half points for each second of his paw, twice as much for a critical blow, nothing from a Maul. Blood Frenzy: five more.
    met={"foe hit":.01} # every blow of the boss misses
    given=lambda f:sum(a-b for _,_,a,b in f.presses)+f.presses[-1][3] # what he spent, and what the last press left
    white=lambda f:sum(t<=f.presses[-1][0] for t in f.swings)
    f=Fight(rolls=met,seconds=30);near(given(f),11.25*white(f),"a swing")
    for talents,each in (({},22.5),(dict(bloodFrenzy=2),27.5)):
        crit=Fight(talents,rolls=dict(met,**{"mh hit":.9999}),seconds=30);near(given(crit),each*white(crit),"a critical swing")
    # Enrage, ten seconds before the pull: ten points at once, then two a second.
    early=Fight(rolls=met,options=dict(noEnrage=False),seconds=30);assert early.presses[0][2]>=30-1e-6 and early.presses[0][0]<f.presses[0][0],early.presses[0]
    helm=Fight(rolls=met,options=dict(noEnrage=False),seconds=30,gear={1:8345});assert helm.presses[0][2]>=35-1e-6,helm.presses[0]
    # A missed technique gives four fifths of its price back: Swipe gives none.
    missed=Fight(dict(primalBite=1),rolls={"Primal Bite hit":.001,"Swipe hit":.001});assert missed["Primal Bite"].miss and missed["Swipe"].miss
    # Natural Reaction: five points for a dodge. The first blow comes with the pull, the others every three seconds.
    f=Fight(dict(naturalReaction=5),rolls={"foe hit":.05,"natural reaction":.01},seconds=29)
    near(given(f),11.25*white(f)+5*int(f.presses[-1][0]/3+1),"a dodge")
    print("Rage of a bear: his swings, critical or not, Enrage and its helm, what a miss gives back, two talents OK")
def threat():
    """2.15 times the damage, more for each technique, and five for a point of rage that something gives (forms.go, spells_auto_gen.go)."""
    LOUD={"Maul":1.2,"Primal Bite":2.1,"Swipe":1.75}
    def total(f,flat=0):
        return 2.15*(beside(f,"damage")*f.seconds+sum((n-1)*f.total(k) for k,n in LOUD.items())+.5*(f.total("Lacerate")-f.torn())+1.3*f.torn()+flat)
    for talents in ({},dict(primalBite=1),dict(primalBite=1,lacerate=1)):
        f=Fight(talents);near(beside(f,"threat")*f.seconds,total(f),talents)
    f=Fight(options=dict(noRoar=False,noFaerie=False));near(beside(f,"threat")*f.seconds,total(f,48*len(f.times("Demoralizing Roar"))+120*len(f.times("Faerie Fire"))),"what deals no damage")
    # Enrage gives twelve points of threat a point of rage or so: five, and what the form adds, once the fight has begun.
    a,b=(Fight(options=dict(noEnrage=x),seconds=2,rolls={"foe hit":.01}) for x in (True,False))
    extra=(beside(b,"threat")*2-total(b))-(beside(a,"threat")*2-total(a));near(extra,5*2*2.15,"the last tick of Enrage",.01)
    # Feral Instinct belongs to Swipe alone, Subtlety quiets what is of nature: what thorns deal and Faerie Fire.
    loud,quiet=(Fight(t,options=dict(noFaerie=False),buffs=("thorns",)) for t in ({},dict(subtlety=3)))
    assert beside(loud,"damage")==beside(quiet,"damage") and beside(quiet,"threat")<beside(loud,"threat")
    print("Threat of a bear: the form, four techniques, a roar, Faerie Fire, Enrage, Subtlety OK")
def pieces():
    """What his idols, his helm and his sets give him (item_idols.go, items_sets.go), and what is said of the others."""
    vm=load();g=vm.globals();D,F=g.DeltaSimClasses.active.combat,g.DeltaSimFoe
    assert Fight(gear={18:23198}).costs("Maul")=={13} and Fight(gear={18:23198}).costs("Swipe")=={18},"Idol of Brutality"
    enrage=dict(options=dict(noEnrage=False),rolls={"foe hit":.01});plain,idol=Fight(**enrage),Fight(gear={18:272428},**enrage)
    near(idol.presses[0][2]-plain.presses[0][2],10,"Enraged Idol")
    twins=lambda u:Fight(dict(primalBite=1,lacerate=1),gear={18:279251},rolls=dict(twins=u)).times("Primal Bite")
    often,never=twins(.05),twins(.5);assert min(b-a for a,b in zip(often,often[1:]))<6-1e-6<=min(b-a for a,b in zip(never,never[1:])),(often,never)
    # The Feralheart: one blow received in thirty gives ten points of rage.
    worn={1:226801,3:226798,5:226804,7:226799};held=lambda u:sum(a-b for _,_,a,b in Fight(gear=worn,rolls={"foe hit":.5,"feralheart":u},seconds=30).presses)
    assert held(.03)>=held(.04)+60 and Fight(gear={k:worn[k] for k in (1,3,5)},rolls={"foe hit":.5,"feralheart":.03},seconds=30).presses[-1][3]<100
    # What is played is read, what is not is said, what is worth nothing for him stays quiet.
    for id,n,text in ((185,5,"points de rage"),(1667,4,"points de rage"),(2113,5,"non comptée"),(261,4,"non compté"),(534,3,"non comptés"),(494,3,None)):
        said=D.step(id,n);assert said is None if text is None else isinstance(said,str) and text in said,(id,n,said)
    print("Pieces of a bear: three idols, the helm, what his sets say OK")
def roles():
    """The cat, the bear, the caster and the healer of one Druid: whatever he was before, the same words, preparation and numbers."""
    import classes
    STATE=r"""
local D,M,I=S.class.combat,DeltaSimProfiles,DeltaSimEffectInfo
local function keys(t) local l={};for k,v in pairs(t or {}) do l[#l+1]=tostring(k).."="..tostring(type(v)=="table" and "t" or v) end;table.sort(l);return table.concat(l,",") end
local function all(t) local l={};for k in pairs(t) do l[#l+1]=k end;table.sort(l);return l end
function photo()
 local out={}
 local function add(word,v) out[#out+1]=word..": "..tostring(v) end
 add("role",R.now.key);add("engine",S.engine);add("measure",S.measure);add("unit",S.unit);add("food",keys(M.food));add("raid",keys(M.raid))
 if S.mana then
  add("key",S.mana.key);add("steps",keys(S.mana.steps));add("cooldowns",keys(S.mana.cooldowns));add("priority",tostring(S.mana.priority~=nil))
  for _,id in ipairs(all(DeltaSimCatalog.sets)) do for n=2,8 do local said=S.mana.step and S.mana.step(id,n);if said then add("step "..id.."."..n,said) end end end
  for id,steps in pairs(S.mana.setTexts or {}) do add("set "..id,keys(steps)) end
 end
 for _,id in ipairs(all(DeltaSimCatalog.items)) do
  if I.out[id] then add("out "..id,I.out[id]) end
  if I.tips[id] then add("tip "..id,S.note(I.tips[id])) end
  if S.mana and M.partialItem(id) then add("partial "..id,true) end
 end
 for _,key in ipairs(all(S.texts)) do if key:find("^play%.") or key:find("^tune%.") or key:find("^relic%.") or key:find("^fight%.what") or key:find("^bonus%.") then add("text "..key,S.text(key)) end end
 if S.engine then
  local b;for i,x in ipairs(S.class.builds) do if x.role==R.now.key then b=b or i end end
  b=M.preset(b,true,"Tauren");local p=M.build(b,{duration=60,durationVariation=0,target={level=63,armor=3731}})
  add("fight",("%.9f"):format(DeltaSimEngine.Run(p,5,7).dps))
 end
 table.sort(out);return table.concat(out,"\n")
end
"""
    def session():
        vm=classes.session("DRUID",60);vm.execute("start();R=S.roles");vm.execute(STATE,name="state");return vm
    def shot(vm,role):
        vm.execute('R.choose("%s");mockDrain(100000);assert(R.now.key=="%s")'%(role,role));return vm.eval("photo()").split("\n")
    names=("cat","bear","balance","restoration")
    fresh={role:shot(session(),role) for role in names}
    assert fresh["cat"]!=fresh["bear"] and "key: DRUID.bear" in fresh["bear"] and "key: DRUID.cat" in fresh["cat"]
    vm=session();last="?";path=("bear","cat","bear","balance","bear","restoration","bear","cat","balance","cat","restoration","balance","bear")
    for role in path:
        now=shot(vm,role);gone,new=[x for x in fresh[role] if x not in now],[x for x in now if x not in fresh[role]]
        assert not gone and not new,(last,"->",role,gone[:6],new[:6]);last=role
    print("Cat, bear, caster, healer: %d changes of role, and nothing of the last one stays (%d lines read) OK"%(len(path),sum(map(len,fresh.values()))))
def shared():
    """What tests/tank.py asks of every tank."""
    load();tank.answer();tank.safe();tank.coverage()
def screens():tank.screens("DRUID")
RULES=("blows","techniques","rage","threat","pieces","roles","shared")
def rules(*names):
    for name in names or RULES:globals()[name]()
if __name__=="__main__":
    import parallel
    names=[a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".zip")]
    if names and all(n in RULES for n in names):rules(*names)
    else:
        parallel.run("druid_tank",[j for j in (("rules",()),("screens",())) if not names or j[0] in names])
        print("Druid tank OK")
