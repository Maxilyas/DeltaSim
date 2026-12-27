"""The Druid who fights as a cat: each rule of his fight against its number in WoWSims Forever.

    python tests/cat.py                  everything
    python tests/cat.py paws energy      only these

A rule is read on a fight whose luck is fixed: every draw of a purpose gives the same number, or the same few in turn, so
that a technique always hits, is always dodged or always crits. The character wears one weapon made for the test, without any
statistic, and the target has no armor. The place in the reference is beside each rule (revision in DeltaSim/Catalog.lua).
How close whole fights are is measured by tests/cat_check.py."""
import json,sys
from pathlib import Path
import modules

STICK,SLOW,FAST,CLUB=990001,990002,990003,990004
SETUP=r"""
local db,class=DeltaSimCatalog.items,DeltaSimClasses.active
-- A staff whose paw strikes for 40 to 60. A slow and a fast one that deal the same damage a second. A mace with an effect.
db[990001]={name="Stick",kind=13,hand=4,wt="Staff",speed=3,low=120,high=180,stats={},ilvl=60,q=3,phase=1}
db[990002]={name="Slow",kind=13,hand=4,wt="Staff",speed=4,low=160,high=240,stats={},ilvl=60,q=3,phase=1}
db[990003]={name="Fast",kind=13,hand=4,wt="Staff",speed=2,low=80,high=120,stats={},ilvl=60,q=3,phase=1}
db[990004]={name="Club",kind=13,hand=4,wt="Mace",speed=3,low=120,high=180,stats={},ilvl=60,q=3,phase=1}
class.paws[990001],class.paws[990004]=40060,40060
DeltaSimItems.items[990004]={name="Club",procs={{spell=990004,label="Blast",hears="weapon",ppm=60,kind="damage",school="Fire",magic=true,canCrit=true,min=100,max=100}}}
local E,M=DeltaSimEngine,DeltaSimProfiles
local streams=E.Streams
LOG={}
function play(b,set,rolls,usual,n)
 LOG={}
 local drawn={}
 E.Streams=rolls and function()
  return setmetatable({},{__index=function(_,name)
   local q=rolls[name] or name:find("damage") and rolls.damage or usual
   if type(q)~="table" then return q end
   drawn[name]=(drawn[name] or 0)+1;return q[(drawn[name]-1)%#q+1]
  end,__newindex=function() end})
 end or streams
 local function told(...) local w={...};for i=1,#w do w[i]=type(w[i])=="number" and string.format("%.6f",w[i]) or tostring(w[i]) end;LOG[#LOG+1]=table.concat(w,"|") end
 E.trace={press=function(...) told("press",...) end,tick=function(...) told("tick",...) end,swing=function(...) told("swing",...) end}
 local p=M.build(b,set);assert(not p.error,p.error)
 local r=E.Run(p,n or 1,7)
 E.Streams,E.trace=streams,nil
 return r,p
end
"""
VM=[]
def load():
    if not VM:
        VM.append(modules.load("DRUID.cat"));VM[0].execute(SETUP,name="tests/cat.py")
    return VM[0]
def table(vm,d):return vm.table_from({k:table(vm,v) if isinstance(v,dict) else v for k,v in d.items()})
class Fight:
    """One fight with fixed luck. rolls: {stream: a number between 0 and 1, or several in turn}; the others give `usual`."""
    def __init__(self,talents=None,weapon=STICK,seconds=60,rolls=None,usual=.6,race="Tauren",buffs=(),target=None,options=None,gear=None,consumes=(),ench=None,stones=None):
        vm=self.vm=load();g=vm.globals()
        worn={16:weapon} if weapon else {}
        worn.update(gear or {})
        b=dict(gear=worn,ench=ench or {},suffix={},talents=talents or {},options=options or {},buffs={k:True for k in buffs},consumes={k:True for k in consumes},stones=stones or {},poisons={},race=race,level=60,loose=True)
        # The state of a stream whose next draw is u, whatever was drawn before.
        mod,mul=int(g.DeltaSimEngine.MOD),int(g.DeltaSimEngine.MUL);back=pow(mul,-1,mod)
        state=lambda u:vm.table_from([state(x) for x in u]) if isinstance(u,tuple) else round(u*mod)*back%mod
        foe=dict(dict(level=63,armor=0,curseOfRecklessness=True),**(target or {}))
        luck=dict(dict(damage=.5,reaction=.5,energy=.5),**(rolls or {}))
        self.r,self.p=g.play(table(vm,b),table(vm,dict(duration=seconds,durationVariation=0,target=foe)),vm.table_from({k:state(v) for k,v in luck.items()}),state(usual))
        rows=[x.split("|") for x in g.LOG.values()]
        # time, energy before, energy after, combo points after, mana after
        self.presses=[(x[2],float(x[1]),*(float(v) for v in x[4:8])) for x in rows if x[0]=="press" and x[3]=="true"]
        self.ticks=[(x[2],float(x[1])) for x in rows if x[0]=="tick"]
        self.swings=[float(x[1]) for x in rows if x[0]=="swing"]
    def __getitem__(self,name):return self.r.abilities[name]
    def hit(self,name):
        """Average damage of what landed."""
        a=self.r.abilities[name];return a.dps*self.p.duration/(a.hits+a.crits)
    def tick(self,name,share=0):
        """Average damage of a tick, once the blow that opens it is taken away."""
        a=self.r.abilities[name];return (a.dps*self.p.duration-share)/a.ticks
    def times(self,name):return [q[1] for q in self.presses if q[0]==name]
    def costs(self,name):return {round(q[2]-q[3],3) for q in self.presses if q[0]==name}
    def order(self):return [q[0] for q in self.presses]
def near(a,b,what,by=1e-3):assert abs(a-b)<=by*max(1,abs(b)),(what,a,"expected",b)

# A naked Tauren: 70 Strength, 55 Agility, and 120 of the form, less twenty (forms.go, base_stats_auto_gen.go).
AP=2*70-20+55+120
PAW=50+AP/14
CAT=dict(shreddingAttacks=3)

def paws():
    """The paw: the damage a second of the weapon, a fifth less or more, once a second (forms.go, feralWeapon)."""
    vm=load();g=vm.globals();M=g.DeltaSimProfiles
    def paw(**b):
        p=M.build(table(vm,dict(dict(suffix={},ench={},talents={},options={},buffs={},consumes={},stones={},poisons={},race="Tauren",level=60,loose=True),**b)),table(vm,dict(duration=180)))
        assert not p.error,p.error
        return p.mh.min,p.mh.max,p.mh.speed
    # As the reference strikes with them, read in its own fight (cat_bench RS_SHEETS=1).
    for id,low,high in ((19323,45,68),(20522,36,54),(21407,27,41),(9449,23,35),(1613,26,40)):assert paw(gear={16:id})==(low,high,1),(id,paw(gear={16:id}))
    assert paw(gear={})==(1,1,1),"bare paws"
    # A stone and an enchant add their number as it is.
    assert paw(gear={16:19323},ench={16:1896},stones={16:12643})==(45+9+8,68+9+8,1),"an enchant and a stone"
    a,b=Fight(weapon=SLOW),Fight(weapon=FAST)
    assert a["Paw"].casts==b["Paw"].casts and abs(a["Paw"].dps-b["Paw"].dps)<1e-6,"the speed of a weapon changes nothing"
    near(Fight()["Paw"].casts,59,"a blow each second, from the end of the run")
    print("The paw of five weapons, without a weapon, with a stone and an enchant OK")

def rips(f,share=1):
    """What the ticks of a fight's Rips deal, by the points that each one was given."""
    total=now=0
    for q in f.presses:
        if q[0]=="Rip":total+=(19+31.9*now+.0114*min(4,now)*AP)*len([t for n,t in f.ticks if n=="Rip" and q[1]<t<=q[1]+12.001])
        now=q[4]
    assert total
    return total*share
def damage():
    """What each technique deals before the armor (druid/*.go, spell_data_auto_gen.go)."""
    f=Fight(CAT)
    near(f.hit("Paw"),PAW,"a blow of the paw")
    near(f.hit("Shred"),2*(PAW+80),"Shred, 80 more and 200 %")
    rake=76+.065*AP
    near(f["Rake"].dps*60,f["Rake"].hits*rake+f["Rake"].ticks*(42+.065*AP),"Rake, then a tick every three seconds")
    near(f["Rip"].dps*60,rips(f),"the ticks of Rip: the points, and the attack power for four of them at most")
    near(Fight().hit("Claw"),1.4*(PAW+115),"Claw, 115 more and 140 %")
    wind=Fight(CAT,buffs=("windfuryTotem",),rolls={"wind":.05,"Windfury Totem hit":.5})
    bonus=float(load().globals().DeltaSimCatalog.buffs.battleShout.ap or 0)*0
    assert wind["Windfury Totem"].casts>5
    near(wind["Windfury Totem"].dps*60/(wind["Windfury Totem"].hits+wind["Windfury Totem"].crits),50+(AP+246)/14+bonus,"the strike of Windfury Totem, 246 more attack power")
    # Ferocious Bite reads the points, the attack power and the energy that is left. A target that cannot bleed gets it alone.
    bites=Fight(dict(CAT,predatoryDiscipline=1),options=dict(bloodless=True))
    left=[q[3] for q in bites.presses if q[0]=="Ferocious Bite"]
    assert left and bites["Rip"] is None or bites["Rip"].casts==0,"no bleed on a target that cannot"
    near(bites["Ferocious Bite"].dps*60,sum(87+160*5+.037*5*AP+3.1*e for e in left),"Ferocious Bite at five points")
    book=Fight(dict(CAT,predatoryDiscipline=1),options=dict(bloodless=True,bookBite=True))
    left=[q[3] for q in book.presses if q[0]=="Ferocious Bite"]
    near(book["Ferocious Bite"].dps*60,sum(102+181*5+.037*5*AP+3.3*e for e in left),"Ferocious Bite from the book")
    # He opens with Ravage when he comes unseen: Clearcasting ready and somebody's Faerie Fire on the target.
    sneak=Fight(CAT,options=dict(ready=True),target=dict(faerieFire=True,curseOfRecklessness=False))
    near(sneak.hit("Ravage"),4.35*(PAW+98),"Ravage, 98 more and 435 %")
    # Talents.
    near(Fight(dict(CAT,savageFury=2)).hit("Shred"),1.1*2*(PAW+80),"Savage Fury")
    near(Fight(dict(savageFury=2)).hit("Claw"),1.1*1.4*(PAW+115),"Savage Fury on Claw")
    wise=Fight(dict(CAT,naturalist=5))
    near(wise.hit("Shred"),1.1*2*(PAW+80),"Naturalist");near(wise.hit("Paw"),1.1*PAW,"Naturalist on the paw")
    deep=Fight(dict(CAT,genesis=5));near(deep["Rip"].dps*60,rips(deep,1.1),"Genesis on the ticks")
    sharp=Fight(dict(CAT,naturalInstinct=2),usual=.9999)
    near(sharp.hit("Shred"),2.2*2*(PAW+80),"a critical Shred with Natural Instinct");near(sharp.hit("Paw"),2*PAW,"a critical blow of the paw")
    torn=Fight(dict(CAT,rendAndTear=5),options=dict(bleeding=True))
    near(torn.hit("Shred"),1.15*2*(PAW+80),"Rend and Tear on a target that bleeds");near(torn.hit("Paw"),PAW,"the paw has none of it")
    assert Fight(dict(CAT,rendAndTear=5),options=dict(bloodless=True,bleeding=True)).hit("Shred")<torn.hit("Shred"),"nothing bleeds on a target that cannot"
    print("Damage of eight techniques, two ranks of Ferocious Bite and six talents OK")

def energy():
    """Energy: one point each tenth of a second, what a technique costs and gives back (energy.go, attributes.go, poised.go)."""
    f=Fight(CAT)
    first=f.presses[0]
    assert first[0]=="Rake" and abs(first[2]-100)<1e-6 and abs(first[3]-70)<1e-6,("the first technique costs ten less",first)
    later=[q for q in f.presses[1:] if q[0]=="Shred"]
    assert {round(q[2]-q[3]) for q in later}=={42},"Shred costs 60, less 18 with the talent"
    assert Fight().costs("Claw")<={35.0,45.0},"Claw costs 45"
    for a,b in zip(f.presses,f.presses[1:]):
        # A whole tick can fall on either side of a technique.
        assert abs(min(100,a[3]+10*(b[1]-a[1]))-b[2])<=1.01,("ten points a second",a,b)
    # Four fifths come back when it does not land.
    dodged=Fight(CAT,rolls={"Shred hit":.1})
    assert {round(q[2]-q[3],1) for q in dodged.presses if q[0]=="Shred"}<={8.4,6.4},"a dodged Shred gives four fifths back"
    assert all(q[4]<=5 for q in f.presses)
    # Clearcasting: a free technique, and the ten points of the first one wait for the next.
    clear=Fight(CAT,options=dict(ready=True))
    a,b=clear.presses[:2]
    assert a[0]=="Shred" and a[2]-a[3]==0,("the free one",a);assert round(b[2]-b[3]) in (30,32),("the next is still ten cheaper",b)
    # Omen of Clarity goes off on a landed blow, once in ten seconds (omen_of_clarity.go).
    omen=Fight(CAT,rolls={"omen":.001})
    free=[q for q in omen.presses if q[0] in ("Shred","Rake","Rip") and q[2]==q[3]]
    assert 4<=len(free)<=6,("one free technique each ten seconds",len(free))
    # A chance for each second of what strikes: one of his paw, three of the staff that he holds out of his form.
    slow=Fight(dict(CAT,shiftingPower=1,furor=5),seconds=60,rolls={"omen":.05});left=slow.times("Innervate")
    free=[q[1] for q in slow.presses if q[0] in ("Shred","Rake","Rip","Ferocious Bite") and q[2]==q[3]]
    assert len(left)==1 and len(free)==1 and left[0]<free[0]<left[0]+4,("only the blow of the staff",left,free)
    # Four points a second from his set. A new one that comes at each blow lets the second that ends there pay first (items_sets.go).
    feral=Fight(CAT,gear={1:226792,3:226790,9:226788,8:226794},rolls={"27784 mh":.001},seconds=30)
    quiet=[(a,b) for a,b in zip(feral.presses,feral.presses[1:]) if 1.9<b[1]-a[1]<4 and b[2]<99]
    assert quiet and all(abs((b[2]-a[3])/(b[1]-a[1])-14)<2.6 for a,b in quiet),("fourteen points a second",[(b[2]-a[3])/(b[1]-a[1]) for a,b in quiet])
    print("Energy, its costs, what comes back, Poised and Clearcasting OK")

def points():
    """Combo points (talents_feral_combat.go) and what finishers do with them."""
    f=Fight(CAT)
    now=0
    for q in f.presses:
        if q[0] in ("Shred","Rake","Claw"):assert q[4]==min(5,now+1),("one point",q);now=q[4]
        elif q[0] in ("Rip","Ferocious Bite"):assert now>=4 and q[4]==0,("all of them",q);now=0
    crit=Fight(dict(CAT,bloodFrenzy=2),usual=.9999);now=0
    for q in crit.presses:
        if q[0]=="Shred":assert q[4]==min(5,now+2),("two on a critical strike",q)
        now=q[4]
    half=Fight(dict(CAT,bloodFrenzy=1),usual=.9999,rolls={"frenzy":(.4,.6)});gained=[]
    now=0
    for q in half.presses:
        if q[0] in ("Shred","Rake"):gained.append(q[4]-now)
        now=q[4]
    assert {1,2}<=set(gained),"one rank: every other time"
    print("Combo points, Blood Frenzy and finishers OK")

def shifting():
    """Shifting Power, Innervate and what it asks (shifting_power.go, innervate.go, forms.go)."""
    T=dict(CAT,shiftingPower=1)
    f=Fight(T,seconds=120)
    x=[q for q in f.presses if q[0]=="Shifting Power"]
    assert x and all(q[2]<=53.01 and abs(q[3]-min(100,q[2]+40))<1e-6 for q in x),"forty points of energy, under 53"
    gaps=[b-a for a,b in zip(f.times("Shifting Power"),f.times("Shifting Power")[1:])]
    assert min(gaps)>=8-1e-6 and min(gaps)<8.5,("every eight seconds",min(gaps))
    def paid(f):
        """What the first Shifting Power took from the bar, which was full."""
        return f.p.mana-next(q[5] for q in f.presses if q[0]=="Shifting Power")
    near(paid(f),684,"its price in mana")
    near(paid(Fight(dict(T,naturalShapeshifter=3))),.7*684,"Natural Shapeshifter")
    # Five seconds without his Spirit, to the very moment of the payment and not to the last tenth (mana.go, SpendCost).
    dry=Fight(T,options=dict(noInnervate=True));bar=[q for q in dry.presses if q[0]=="Shifting Power"];rate=50/4+(dry.p.spirit-50)/8
    assert len(bar)>=4 and all(abs(b[5]-a[5]+684-rate*(b[1]-a[1]-5))<1e-3 for a,b in zip(bar,bar[1:])),("mana between two payments",[(q[1],q[5]) for q in bar])
    near(paid(Fight(dict(T,naturalShapeshifter=3),gear={18:263411})),.7*644,"the Idol of Shifting Tides, before the talent")
    helm=[q for q in Fight(T,gear={1:8345}).presses if q[0]=="Shifting Power"]
    assert all(abs(q[3]-min(100,q[2]+45))<1e-6 for q in helm),"five more points with the Wolfshead Helm"
    idol=Fight(T,gear={18:272427},seconds=120).times("Shifting Power")
    assert abs(min(b-a for a,b in zip(idol,idol[1:]))-7.5)<.5,"the Howling Idol, half a second sooner"
    assert not Fight(T,options=dict(noShift=True)).times("Shifting Power"),"a habit that is off"
    # Without anybody's help his mana runs out: he leaves his form for Innervate and comes back at once.
    low=Fight(dict(T,furor=5),seconds=180)
    t=low.times("Innervate")
    assert len(t)==1,("one Innervate",t)
    i=low.order().index("Innervate");cast,back=low.presses[i],low.presses[i+1]
    assert cast[5]<1400 and cast[2]<=30.01,("under 1 400 points of mana and 30 of energy",cast)
    assert back[0]=="Cat Form" and abs(back[1]-cast[1]-1.5)<.02,("the form comes back with the global cooldown",back)
    near(back[3],min(100,cast[2]+15),"Furor gives back the energy that he had, and what would have come",.05)
    assert Fight(T,seconds=180).presses[[q[0] for q in Fight(T,seconds=180).presses].index("Cat Form")][3]<1e-6,"without Furor he starts from nothing"
    # The blow that the paw had begun lands with the weapon in his hands.
    held=[t for t in low.swings if cast[1]<t<=back[1]]
    assert 1<=len(held)<=2,held
    # Five times his own regeneration, all of it while he casts (mana.go): a quarter of 50 points of Spirit, an eighth of the rest.
    again=next(q for q in low.presses[i+2:] if q[0]=="Shifting Power")
    near((again[5]+684-back[5])/(again[1]-back[1]),5*(50/4+(low.p.spirit-50)/8),"mana under Innervate",.05)
    print("Shifting Power, its price and its pieces, Innervate and Furor OK")

def clock():
    """Moments: the run, the global cooldown of one second, the reaction (gcd.go, apl.go, movement)."""
    f=Fight(CAT)
    near(f.swings[0],1.785,"twenty yards with Dash");near(f.presses[0][1],1.785+(1.785//.25+1)*.25-1.785,"the first look after the run")
    assert abs(Fight(CAT,race="NightElf").swings[0]-1.75)<.002,"a Night Elf runs faster"
    x=[q[1] for q in f.presses]
    assert min(b-a for a,b in zip(x,x[1:]))>=1-1e-6,"one second between two techniques"
    y=f.swings
    assert all(abs(b-a-1)<1e-5 for a,b in zip(y,y[1:])),"a blow each second"
    sky=Fight(CAT,race="WindshaperSkyborne").swings
    assert abs(sky[1]-sky[0]-1/1.02)<1e-5,"a Skyborne strikes 2 % faster"
    # Rake ticks each three seconds, Rip each two, for 9 and 12 seconds.
    for name,step,count in (("Rake",3,3),("Rip",2,6)):
        start=f.times(name)[0];t=[t for n,t in f.ticks if n==name][:count]
        assert all(abs(t[i]-start-step*(i+1))<1e-5 for i in range(count)),(name,start,t)
    # He waits for the end of a bleed: never two at once.
    for name,length in (("Rake",9),("Rip",12)):
        t=f.times(name);assert all(b-a>=length for a,b in zip(t,t[1:])),(name,"is never cut short",t)
    print("The run, the global cooldown, the blows and the ticks OK")

def pieces():
    """Pieces that change a technique, sets, trinkets and effects of a weapon (item_idols.go, item_sets.go, items_sets.go)."""
    vm=load()
    assert Fight(gear={18:22397}).costs("Claw")<={33.0,43.0},"the Idol of Ferocity, two points less"
    f=Fight(CAT,gear={18:220606});t=[t for n,t in f.ticks if n=="Rip"][:7]
    assert abs(t[6]-f.times("Rip")[0]-14)<1e-5,"the Idol of the Dream, one more tick of Rip"
    # The Idol of Primal Attraction: every Shred that deals damage makes a running Rake last a second longer. Its ticks keep their
    # time, and an end between two of them deals a whole one (dot.go, ExtendExpiry).
    f=Fight(dict(CAT,shiftingPower=1),gear={18:278969});start=f.times("Rake")[0]
    shreds=[t for t in f.times("Shred") if t>start]
    ticks=[t for n,t in f.ticks if n=="Rake"]
    end=start+9
    for s in shreds:
        if s<end:end=min(end+1,s+9)
    mine=[t for t in ticks if t<=end+1e-6]
    regular=[t for t in mine if abs((t-start)/3-round((t-start)/3))<1e-5]
    assert abs(mine[-1]-end)<1e-5 and len(mine)-len(regular)<=1,("a longer Rake",end,mine)
    demon=Fight(dict(CAT,shiftingPower=1),gear={18:278969},target=dict(mob=2))
    assert len(demon.times("Rake"))<=len(f.times("Rake")),"three seconds against a demon"
    # Feralheart at four pieces and Wildheart at five: four points of energy a second for five seconds (wildheartEnergize).
    heart={1:16720,3:16708,5:16721,6:16713,9:16710}
    sets=vm.globals().DeltaSimItems.sets
    assert sets[1667].bonuses[4] is not None and sets[185].bonuses[5] is not None
    # An effect of the weapon goes off on the blows of the paw alone, never on a technique (aura_helpers.go, canProcFrom).
    club=Fight(CAT,weapon=CLUB,rolls={"990004mh mh":.5})
    landed=club["Paw"].hits+club["Paw"].crits+club["Paw"].glance
    assert club["Blast"].hits+club["Blast"].crits+club["Blast"].miss==landed,(club["Blast"].hits,landed)
    # What no form allows is never used, a trinket of mana waits until all that it gives fits.
    I=vm.globals().DeltaSimClasses.active
    g=vm.globals();worn=[id for id in I.barred if g.DeltaSimCatalog["items"][id]]
    assert len(worn)==9 and all("forme de félin" in g.DeltaSimEffectInfo.out[id] for id in worn),("the pieces that no form allows are told",worn)
    bones=Fight(CAT,gear={13:280065});assert bones["Behemoth Bones"] is None,"never used in his form"
    drip=Fight(dict(CAT,shiftingPower=1),gear={13:23027},seconds=30);used=drip["Warmth of Forgiveness"]
    assert used.casts==1,"500 points of mana as soon as they fit"
    # A potion of 1800 points on average: a fifth more with the Alchemist's Stone (consumable_potion.go).
    def left(gear):
        f=Fight(dict(CAT,shiftingPower=1),gear=gear,consumes=(13444,),rolls={"mana potion":.5},options=dict(noInnervate=True))
        assert f["Major Mana Potion"].casts==1
        return [q[5] for q in f.presses if q[0]=="Shifting Power"][4]
    assert abs(left({13:13503})-left({})-360)<15,("the Alchemist's Stone",left({13:13503}),left({}))
    # Most explosives go in no form either: one that he throws all the same waits until Innervate has made him leave his.
    T=dict(CAT,shiftingPower=1,furor=5)
    sapper=Fight(T,seconds=100,consumes=(10646,));assert sapper["Goblin Sapper Charge"].casts==1
    # The mark of Blackhand's Breadth is on the first target alone: fewer critical strikes for the others, no miss more (seventeen in a hundred).
    many=Fight(T,seconds=20,gear={13:13965},target=dict(count=3),consumes=(10646,),rolls={"bomb":.5,"bomb adds":.175})["Goblin Sapper Charge"]
    assert (many.hits,many.miss)==(3,0),(many.hits,many.miss)
    short,long=Fight(T,seconds=14,consumes=(18641,)),Fight(T,seconds=60,consumes=(18641,))
    assert short["Dense Dynamite"] is None and not short.times("Innervate") and long["Dense Dynamite"].casts==len(long.times("Innervate"))==1,"dynamite in a form"
    assert any("forme de félin" in w for w in long.p.warnings.values()),"nobody says it"
    quick=Fight(CAT,consumes=(12450,));assert all(abs(b-a-1)<1e-5 for a,b in zip(quick.swings,quick.swings[1:])),"Juju Flurry in a form"
    rune=Fight(dict(CAT,shiftingPower=1),gear={13:19340},seconds=40)
    spent=[(q[1],q[5]) for q in rune.presses if q[0]=="Shifting Power"]
    assert spent[0][0]<21 and spent[0][1]>=rune.p.mana-1e-6 and spent[-1][1]<rune.p.mana,("free for twenty seconds",spent)
    print("Idols, sets, a weapon and explosives in his form, trinkets of mana and the Rune of Metamorphosis OK")

def places():
    """Where he stands, and a target that cannot bleed (target.go, newAttackTableHand; adaptive.apl.siml)."""
    side=Fight(CAT,options=dict(place="side"))
    assert not side.times("Shred") and side.times("Claw"),"beside the target, Claw takes the place of Shred"
    front=Fight(CAT,options=dict(place="front"),rolls={"mh hit":.2})
    behind=Fight(CAT,rolls={"mh hit":.2})
    assert front["Paw"].dodge>0 and behind["Paw"].dodge==0,"in front of it, fourteen blows in a hundred are parried"
    dry=Fight(CAT,options=dict(bloodless=True))
    assert not dry.times("Rip") and not dry.times("Rake") and dry.times("Ferocious Bite"),"no bleed on a target that cannot"
    # Faerie Fire: from afar, then each time it ends, and only where nobody else lowers that armor.
    alone=Fight(CAT,target=dict(curseOfRecklessness=False),seconds=100)
    t=alone.times("Faerie Fire")
    assert t[0]==0 and 40<=t[1]-t[0]<42,("before the run, then after forty seconds",t)
    assert not Fight(CAT).times("Faerie Fire"),"another curse holds that place"
    print("Behind, beside, in front, and without bleeding OK")

def coverage():
    """Every piece that he can wear: its effect is played, or the player reads why it is not."""
    vm=load()
    kinds=vm.eval('''(function()
 local db,M,I,info,D=DeltaSimCatalog,DeltaSimProfiles,DeltaSimItems,DeltaSimEffectInfo,DeltaSimClasses.active.combat
 local plays={extra=true,damage=true,energy=true,mana=true,buff=true,armor=true}
 local uses={mana=true,shapes=true,observed=true,delivery=true,unstable=true,ascend=true,guardian=true,eranikus=true,periodic=true,damage=true,medallion=true,badge=true}
 -- What a piece gives outside its procs and its use: mana with each potion (the fight), Strength while he bleeds (the sheet).
 local fields={name=true,procs=true,onUse=true,manaPotion=true,bleedStrength=true}
 local n,open,bad=0,0,{}
 for id,i in pairs(db.items) do
  local fits;for _,s in ipairs(M.slots) do fits=fits or M.fits(i,s) end
  if fits and not i.leveling and id<990000 then
   local e=I.items[id]
   if M.partialItem(id) then open=open+1
   elseif e then
    n=n+1
    for k in pairs(e) do if not fields[k] then bad[#bad+1]=id.." field "..tostring(k) end end
    for _,a in ipairs(e.procs or {}) do if not plays[a.kind] and not info.out[id] then bad[#bad+1]=id.." "..tostring(a.kind) end end
    local u=e.onUse
    if u and u.custom and not uses[u.custom] then bad[#bad+1]=id.." use "..u.custom end
   elseif D.read[id] then n=n+1
   elseif i.special and not info.out[id] and not D.low[id] and not D.grip[id] then bad[#bad+1]=id.." silent" end
  end
 end
 return table.concat({n,open,table.concat(bad,", ")},"|")
end)()''')
    n,open_,bad=kinds.split("|")
    assert not bad,("pieces that nobody plays or tells",bad)
    assert int(n)>150 and int(open_)<=24,(n,open_)
    print("%s pieces whose effect is played, %s named as not counted, none silent OK"%(n,open_))

def pages():
    """What he answers to the pages: his build, his habits, his techniques in the damage meter, an unreadable talent tree."""
    vm=load();g=vm.globals();D=g.DeltaSimClasses.active.combat;M=g.DeltaSimProfiles
    parse=g.DeltaSimCharacter.ParseTalentString
    assert D.style(parse("050021-53200032123012125001-055"))=="cat" and D.style(parse("050012-50230302123110125011-055"))=="hybrid"
    b=vm.table_from({"talents":parse("050021-53200032123012125001-055"),"options":vm.table_from({"style":"cat","bookBite":True,"place":"front","noRake":True})})
    D.auto(b,True);assert b.options.bookBite and b.options.place=="front" and not b.options.noRake,"a new start keeps the facts and forgets the habits"
    assert D.meter("Paw")==0 and D.meter("Windfury Totem")==10610 and D.icon("Ferocious Bite",b)==31018
    # Fifty points of Strength or Agility are worth as much with a potion that adds some and fades: no bonus is lost on the way.
    def worth(name,consumes):
        vm.globals().run=vm.eval("function(p) return DeltaSimEngine.Run(p,60,5).dps end")
        q=M.build(table(vm,dict(gear={16:STICK},ench={},suffix={},talents={},options={},buffs={},consumes=consumes,stones={},poisons={},race="Tauren",level=60,loose=True)),table(vm,dict(duration=60,durationVariation=0)))
        before=vm.globals().run(q);next(w for w in D.weights.values() if w.label==name).change(q);return vm.globals().run(q)-before
    for name in ("Force","Agilité"):
        a,b=worth(name,{}),worth(name,{13442:True})
        assert a>5 and abs(b/a-1)<.25,(name,a,b)
    # Every number is one that the estimates can read: a change of Strength is no unknown (Estimate.lua).
    p=M.build(table(vm,dict(gear={16:STICK},ench={},suffix={},talents={},options={},buffs={},consumes={},stones={},poisons={},race="Tauren",level=60,loose=True)),table(vm,dict(duration=180)))
    known={"target","talents","options","buffs","consumes","stones","poisons","equipment","ench","enchants","sets","rates","mh","stats","warnings","partial","granted"}
    odd=[k for k,v in p.items() if type(v).__name__=="_LuaTable" and k not in known]
    assert not odd,("tables that no estimate reads",odd)
    print("Builds, habits, damage meter and the fields of a profile OK")

SCREENS=r"""
start();R=S.roles;W,B,P=S.workshop,S.bench,S.planner
C_Spell=C_Spell or {};local ask=C_Spell.GetSpellName
C_Spell.GetSpellName=function(id) return id==9830 and "Lambeau du client" or ask and ask(id) or nil end
S.state.talentString=learn("cat",60);dress(60);reread();open()
assert(S.engine=="mana" and S.mana==S.class.combat and S.mana.key=="DRUID.cat" and S.unit=="DPS" and not S.ep and not S.facts.available() and R.now.key=="cat",tostring(S.engine))
S.context.write(DeltaSimDB,"dungeon");S.changed();DeltaSimDB.iterations=100
-- What a sentence must never say to a cat, whatever the page.
local never={"poison","Voleur","Chasseur","Paladin","%f[%a]Mage%f[%A]","familier","Sceau","Débiter","Embuscade","Attaque pernicieuse","Marque de mort","DeltaSim ne simule pas","à distance","%%[sd]","%f[%a]nil%f[%A]","%f[%a]nan%f[%A]"}
local seen={}
function screen(where)
 S.Draw();assert(not S.lastDrawError,where..": "..tostring(S.lastDrawError));mockDrain(200000);S.Draw();assert(not S.lastDrawError,where..": "..tostring(S.lastDrawError))
 local all={}
 for _,c in ipairs(S.layout()) do for _,text in ipairs({c.text or false,c.tip or false,c.nativeTip or false}) do if text then
  -- One of the bosses, the Warrior or the Rogue who makes the target bleed, and what a piece says that nobody shoots with.
  text=tostring(text):gsub("|T.-|t",""):gsub("|cff%x%x%x%x%x%x",""):gsub("|r",""):gsub("Chasseur corrompu",""):gsub("un Voleur",""):gsub("Attaques à distance uniquement","");all[#all+1]=text
  for _,word in ipairs(never) do assert(not text:find(word),where..": "..word.." in "..text) end
  for word in text:gmatch("%f[%a]%l+%.%a[%a%d%.]*") do assert(not word:find("^%l+%.%l+$") or DeltaSim.texts[word]==nil and not word:find("^play") and not word:find("^source") and not word:find("^bonus") and not word:find("^relic"),where..": the key "..word) end
 end end end
 for _,q in ipairs({S.goals.error or false,S.auto.lastError or false,S.auto.lastTipError or false,S.bench.error or false,S.fight.lastError or false,P.lastError or false,S.search.lastError or false}) do assert(not q,where..": "..tostring(q)) end
 seen[where]=table.concat(all,"\n");return seen[where]
end
local function says(where,...) for _,word in ipairs({...}) do assert(seen[where]:find(word,1,true),where.." does not say "..word) end end
E.navigate(1);screen("bags");says("bags","DPS")
local answered=0;for _,item in ipairs(S.loot.bags) do for _,row in ipairs(S.verdict.current(item).rows) do if row.margin then answered=answered+1 end end end
assert(answered>=8,answered)
for _,item in ipairs(S.loot.bags) do E.navigate(1);E.pick=item.key;screen("piece "..item.id) end
for _,slot in ipairs({1,2,5,13,16,18}) do E.navigate(1);E.pickSlot(slot);screen("slot "..slot) end
E.enter(1)
E.navigate(3);screen("fight");says("fight","Lambeau du client","Coups de patte","Déchirure","Griffure","que tu frappes dans le dos","1 % de critique")
for _,name in ipairs({"Paw","Shred","Claw","Rake","Rip","Ferocious Bite","Ravage","Shifting Power","Innervate","Cat Form","Faerie Fire","Windfury Totem"}) do assert(S.mana.icon(name,S.sheet) and (S.texts["source."..name] or name=="Windfury Totem"),name) end
-- What one more point brings: Strength and Agility before attack power, in the words of the page.
mockDrain(200000);local worth={};for _,q in ipairs(S.weights) do worth[q.name]=q.value end
assert(worth["Force"]>worth["Puissance d'attaque"] and worth["Agilité"]>worth["Puissance d'attaque"] and worth["Critique"]>3,worth["Force"])
S.context.write(DeltaSimDB,"solo");S.changed();screen("solo fight");S.context.write(DeltaSimDB,"dungeon");S.changed()
-- The five rooms of the workshop.
for _,q in ipairs({{"pieces",18},{"pieces",16},{"talents"},{"prep"},{"target"},{"sets"}}) do E.lab(q[1],q[2]);screen(q[1]..tostring(q[2] or "")) end
for id in pairs(S.mana.read) do assert(DeltaSimEffectInfo.tips[id] and not DeltaSimProfiles.partialItem(id),id) end
E.lab("pieces",18);screen("idols");says("idols","Idole")
local measured=0;for _,q in ipairs(W.rooms.pieces.rows) do if q.value and q.value.margin then measured=measured+1 end end;assert(measured>=5,measured)
for _,aspect in ipairs({"enchant","stone"}) do E.lab("pieces",16);W.rooms.pieces.pick(16,aspect);screen(aspect) end
says("stone","dégâts de l’arme");assert(not seen.stone:find("dégâts des sorts",1,true),"an oil for spells")
E.lab("prep");for _,part in ipairs({"group","drink","enemy"}) do W.rooms.prep.part=part;screen("prep "..part) end
says("prep group","Totem Furie-des-vents","Jugement de sagesse","Bénédiction des rois");says("prep enemy","Fracasser","Don d’Arthas")
W.rooms.prep.part="drink";screen("prep drink");local offered={};for _,q in ipairs(W.rooms.prep.rows) do offered[q.id]=q end
assert(offered[7676] and offered[13442] and offered[13444] and offered[12662] and offered[13452] and not offered[13454] and not offered[21546],"what a cat drinks")
-- Both potions stand side by side, a rune and the tea do not.
W.change(function(b) b.consumes={[13444]=true};DeltaSimProfiles.toggleFood(b,13442);DeltaSimProfiles.toggleFood(b,12662);DeltaSimProfiles.toggleFood(b,7676) end)
assert(S.sheet.consumes[13444] and S.sheet.consumes[13442] and S.sheet.consumes[7676] and not S.sheet.consumes[12662]);W.reset()
E.lab("target");screen("target");says("target","Ratés des techniques","Esquive de la cible","Où tu te tiens","Derrière","Devant","Déchirure","Griffure","Shifting Power","Innervation","Morsure féroce rang 6 apprise")
assert(not seen.target:find("Lucioles",1,true),"somebody else sees to that armor")
W.fight(function(d) d.target.curseOfRecklessness=nil;d.target.faerieFire=nil end);screen("open armor");says("open armor","Lucioles")
local list=W.rooms.target.switches();assert(#list==10,#list)
for _,o in ipairs(list) do
 assert(S.texts["play."..o.key] and S.texts["play."..o.key.."Tip"],o.key)
 for _,v in ipairs(o.values or {{true}}) do
  local before=S.sheet.options[o.key]
  W.change(function(b) if o.values then o.write(b,v[1]) else b.options[o.key]=v[1] end end);assert(S.sheet.options[o.key]==v[1]);screen("habit "..o.key..tostring(v[1]))
  if o.key=="place" and v[1]=="front" then says("habit placefront","Parade de la cible");E.navigate(3);screen("in front");says("in front","sans être dans son dos");E.lab("target") end
  -- A habit is the player's choice: undoing the trials leaves it.
  W.change(function(b) b.options[o.key]=before end)
 end
end
W.fight(function(d) d.target.curseOfRecklessness=true end)
W.fight(function(d) d.target.count=3 end);screen("several enemies");W.fight(function(d) d.target.count=nil end)
-- The searches: talents, habits, the best outfit of the bags, what another place gives.
E.lab("talents");W.rooms.talents.show("best");S.search.start("talents");screen("best talents");assert(S.search.found("talents"),"no answer about talents")
W.rooms.talents.show("models");screen("known builds")
for _,q in ipairs(W.rooms.talents.rows) do assert(q.name=="Tes talents" or q.name:find("Chat",1,true),q.name) end
W.rooms.talents.show("races");screen("races");says("races","Tauren","Elfe de la nuit","Skyborne");W.rooms.talents.show("trees")
E.lab("target");W.rooms.target.tune=true;S.search.start("habits");screen("best habits");assert(S.search.found("habits"),"no answer about habits");W.rooms.target.tune=nil
E.lab("sets");W.rooms.sets.view="best";P.run();screen("best outfit");assert(#S.outfit.results>0)
W.rooms.sets.view="list";W.rooms.sets.models=true;screen("models")
E.navigate(2);G.ask();local n=0;while G.awake and n<60000 do advance();n=n+1 end;screen("places");assert(G.ready and #G.places>4,#G.places);says("places","DPS")
for i=1,4 do E.navigate(4);E.settings=i;screen("settings "..i) end
-- A real fight beside the simulation: each technique on its line, and the one that he never used.
S.state.reviews={{at=1,dps=500,total=500*94,duration=94,label="Un boss",casts={[9830]=30},spells={[9830]=500*40,[0]=500*30,[9896]=500*24}}};S.review.choose(1);E.navigate(3);E.real=true;S.review.compare();mockDrain(400000)
screen("real fight");says("real fight","Shifting Power","Lambeau du client");local r=S.state.reviews[1]
for _,id in ipairs({0,9830,9896,9904,10610}) do assert(r.predicted[id] and r.predicted[id]>5,id) end
E.real=nil
-- Sets, a piece that no form allows, one that waits for a spell, a summoner that nobody measured.
local d=S.describe
assert(d.sets({[185]=5},16706):find("20 points d’énergie en 5 s",1,true) and d.sets({[494]=3},21407):find("30 points d’énergie",1,true) and d.sets({[2115]=5},273888):find("Shifting Power",1,true),d.sets({[494]=3},21407))
assert(DeltaSimProfiles.partialItem(14023) and not DeltaSimProfiles.partialItem(280065) and not DeltaSimProfiles.partialItem(22397))
assert(DeltaSimEffectInfo.out[280065]:find("forme de félin",1,true) and DeltaSimEffectInfo.out[10844]:find("Lucioles",1,true))
-- Every command of the chat.
for _,c in ipairs({"","sacs","banque","butin","objectifs","combat","bilan","atelier","talents","preparation","boss","tenue","favoris","enchants","contexte solo","contexte donjon","contexte","verdict 17068","verdict 1","oublis","quetes",
 "role","role auto","points","stats","dps","favori 17068","run","poison mh ip6","debug","aide","reset"}) do
 printed={};SlashCmdList.DELTASIM(c);mockDrain(100000)
 for _,line in ipairs(printed) do for _,word in ipairs(never) do assert(c:find("poison") or not line:find(word),c..": "..line) end end
end
-- The healer keeps his statistics, the bear and the Balance have fights of their own, and the same number is there when he comes back.
S.auto.set(false);S.seed=234;S.stop();S.simulate(false,true);mockDrain(200000);local dps=S.results.dps
R.choose("restoration");mockDrain(100000)
assert(not S.engine and not S.mana and not S.ep and S.unit=="" and not S.sheet.engine)
for page=1,5 do
 E.navigate(page);mockDrain(60000);S.Draw();assert(not S.lastDrawError,S.lastDrawError)
 for _,c in ipairs(S.layout()) do for _,word in ipairs({c.text or "",c.tip or ""}) do assert(not word:find("DPS",1,true) or word:find("Équilibre",1,true) or word:find("Chat",1,true),page.." "..word) end end
end
R.choose("bear");mockDrain(100000);assert(S.engine=="mana" and S.mana.key=="DRUID.bear" and S.unit=="survie" and not S.ep and S.sheet.engine=="mana",tostring(S.unit))
R.choose("balance");mockDrain(100000);S.read(true);assert(S.engine=="caster" and S.mana.caster and S.unit=="DPS",tostring(S.engine))
E.navigate(1);S.Draw();assert(not S.lastDrawError,S.lastDrawError)
R.choose(nil);mockDrain(100000);assert(S.engine=="mana" and S.unit=="DPS" and S.mana.key=="DRUID.cat" and S.sheet.autoRaid and R.now.key=="cat")
S.context.write(DeltaSimDB,"dungeon");S.changed();S.seed=234;S.stop();S.simulate(false,true);mockDrain(200000);assert(math.abs(S.results.dps-dps)<1e-6,S.results.dps.." after "..dps)
-- The weights that the reference publishes for him are one click away, and the fights come back.
S.toggleMode(true);mockDrain(100000);assert(S.ep and S.unit=="EP" and S.engine=="mana",S.unit)
for page=1,5 do E.navigate(page);screen("points "..page) end;says("points 3","D’où vient ton score","Force")
S.toggleMode(false);mockDrain(100000);assert(not S.ep and S.unit=="DPS")
S.auto.set(true);mockEvent("PLAYER_LOGOUT")
"""
def screens():
    """Everything a level 60 cat opens: names of techniques, his pieces, every habit, the searches, a real fight, the other roles."""
    import classes
    vm=classes.session("DRUID",60)
    vm.execute(SCREENS,name="screens")
    # The sheet comes back at the next login, with the fights.
    again=classes.session("DRUID",60,vm.eval("serialize(DeltaSimDB)"))
    again.execute('start();assert(S.engine=="mana" and S.roles.now.key=="cat" and S.sheet and not S.sheet.fallback)')
    # Talents that nobody can read: the usual role of the class with its usual build, and the page says so.
    blind=classes.session("DRUID",60)
    blind.execute("""
start();R=S.roles;assert(not next(S.live.talents) or S.live.fallback)
assert(R.now.key=="cat" and S.engine=="mana" and S.live.fallback and DeltaSimCharacter.TalentString(S.live.talents)==S.class.builds[S.live.fallback].code and S.class.builds[S.live.fallback].style=="cat",tostring(S.live.fallback))
local p=S.profile();local said;for _,w in ipairs(p.warnings) do said=said or w:find("Chat",1,true) end;assert(not p.error and said,"the stand-in is not said")""")
    print("Pages of a level 60 cat: five pages, five rooms, idols, every habit, the searches, a real fight, the other roles, unreadable talents OK")
def arrival():
    """From 59 to 60: statistics and the fights to come, then fights with the whole sheet. Below 60 nothing fights."""
    import classes
    vm=classes.session("DRUID",59)
    vm.execute("""
start();S.state.talentString=learn("cat",59);dress(59);reread();open()
assert(S.roles.now.key=="cat" and not S.engine and not S.mana and S.facts.available() and S.unit=="" and S.roles.fights())
DeltaSimDB.duration,DeltaSimDB.durationVariation=15,0
local mine;for _,b in ipairs(H.builds()) do if b.role=="cat" then mine=mine or b end end
H.choose(mine);settle();assert(H.applies() and H.now and H.now.ref and not H.now.ref.error and H.now.ref.mh.type=="Paw",tostring(H.lastError))
local later=0;for _,item in ipairs(S.loot.bags) do local v=S.verdict.current(item);assert(v.method=="facts" and not v.delta);if v.ahead then later=later+1;assert(v.ahead.row.unit=="DPS" and v.ahead.row.margin) end end
assert(later>0,"no answer for level 60");H.choose(nil)
levelUp(60);settle();S.state.talentString=learn("cat",60);reread()
assert(S.engine=="mana" and S.mana and S.unit=="DPS" and S.sheet.engine=="mana" and not S.facts.available(),tostring(S.engine))
S.simulate(false,true,true);mockDrain(200000);assert(S.results and S.results.dps>100)
-- A bear has his fights there too.
S.roles.choose("bear");mockDrain(60000);assert(S.engine=="mana" and not S.ep and S.unit=="survie")
""",name="arrival")
    print("From level 59 to 60: answers for later, then the fights begin OK")

QUICK=("paws","damage","energy","points","shifting","clock","pieces","places","coverage","pages","sheets")
def rules(*names):
    for name in names or QUICK:
        if name=="sheets":
            import cat_check;cat_check.sheets()
        else:globals()[name]()
if __name__=="__main__":
    import parallel
    names=[a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".zip")]
    if names and all(n in QUICK for n in names):rules(*names)
    else:
        parallel.run("cat",[j for j in (("rules",()),("arrival",()),("screens",())) if not names or j[0] in names])
        print("Cat OK")
