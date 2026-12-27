"""The Warrior who deals damage: each rule of his fight against its number in WoWSims Forever, and his numbers against
every reference case.

    python tests/warrior.py                  everything
    python tests/warrior.py sheets costs     only these

A rule is read on a fight whose luck is fixed: every draw of a purpose gives the same number, or the same few in turn, so
that a technique always hits, is always dodged or always crits. The character wears one weapon made for the test, without any statistic, and the
target has no armor. The place in the reference is beside each rule (revision in DeltaSim/Catalog.lua). How close whole
fights are is measured by tests/combat_check.py, multi_check.py and varied_check.py."""
import json,sys
from pathlib import Path
import modules

AXE,SWORD,BLADE,SMALL=990001,990002,990003,990004
SETUP=r"""
local db=DeltaSimCatalog.items
-- One two-handed axe, one two-handed sword, two one-handed axes: 150 or 100 damage on average.
db[990001]={name="Axe",kind=13,hand=4,wt="Axe",speed=3.6,low=100,high=200,stats={},ilvl=60,q=3,phase=1}
db[990002]={name="Sword",kind=13,hand=4,wt="Sword",speed=3.6,low=100,high=200,stats={},ilvl=60,q=3,phase=1}
db[990003]={name="Blade",kind=13,hand=2,wt="Axe",speed=2.6,low=50,high=150,stats={},ilvl=60,q=3,phase=1}
db[990004]={name="Small",kind=13,hand=2,wt="Axe",speed=1.6,low=30,high=70,stats={},ilvl=60,q=3,phase=1}
local E,M=DeltaSimEngine,DeltaSimProfiles
local streams=E.Streams
LOG={}
function play(b,set,rolls,usual,n)
 LOG={}
 -- The engine reads a stream once for each draw.
 local drawn={}
 E.Streams=rolls and function()
  return setmetatable({},{__index=function(_,name)
   local q=rolls[name] or name:find("damage") and rolls.damage or usual
   if type(q)~="table" then return q end
   drawn[name]=(drawn[name] or 0)+1;return q[(drawn[name]-1)%#q+1]
  end,__newindex=function() end})
 end or streams
 E.trace={press=function(t,id,done,before,rage) LOG[#LOG+1]=string.format("press|%.6f|%d|%s|%.4f|%.4f",t,id,done and 1 or 0,before,rage) end,
  rage=function(t,n,rage) LOG[#LOG+1]=string.format("rage|%.6f|%.4f|0|0|%.4f",t,n,rage) end}
 local p=M.build(b,set);assert(not p.error,p.error)
 local r=E.Run(p,n or 1,7)
 E.Streams,E.trace=streams,nil
 return r,p
end
"""
class Fight:
    """One fight with fixed luck. rolls: {stream: a number between 0 and 1, or several in turn}; the others give `usual`."""
    def __init__(self,style,talents,weapons=(AXE,),seconds=60,rolls=None,usual=.7,race="Human",buffs=(),target=None,options=None,gear=None,consumes=()):
        vm=self.vm=load();g=vm.globals()
        t=lambda d:vm.table_from({k:t(v) if isinstance(v,dict) else v for k,v in d.items()})
        worn={16:weapons[0]}
        if len(weapons)>1:worn[17]=weapons[1]
        worn.update(gear or {})
        b=dict(gear=worn,ench={},suffix={},talents=talents,options={**dict(style=style,sunder="none"),**(options or {})},buffs={k:True for k in buffs},consumes={k:True for k in consumes},stones={},poisons={},race=race,level=60,loose=True)
        # The state of a stream whose next draw is u, whatever was drawn before.
        mod,mul=int(g.DeltaSimEngine.MOD),int(g.DeltaSimEngine.MUL);back=pow(mul,-1,mod)
        state=lambda u:vm.table_from([state(x) for x in u]) if isinstance(u,tuple) else round(u*mod)*back%mod
        foe=dict(level=63,armor=0,**(target or {}))
        self.r,self.p=g.play(t(b),t(dict(duration=seconds,durationVariation=0,target=foe)),t({k:state(v) for k,v in dict(dict(damage=.5,reaction=.5),**(rolls or {})).items()}),state(usual))
        rows=[x.split("|") for x in g.LOG.values()]
        self.presses=[(float(x[1]),int(x[2]),float(x[4]),float(x[5])) for x in rows if x[0]=="press" and x[3]=="1"]
        self.gains=[(float(x[1]),float(x[2]),float(x[5])) for x in rows if x[0]=="rage"]
    def __getitem__(self,name):return self.r.abilities[name]
    def hit(self,name):
        """Average damage of what landed."""
        a=self.r.abilities[name];return a.dps*self.seconds/(a.hits+a.crits)
    @property
    def seconds(self):return self.p.duration
    def times(self,id):return [t for t,i,_,_ in self.presses if i==id]
    def costs(self,id):return {round(a-b,3) for _,i,a,b in self.presses if i==id}
    def gap(self,id):
        x=self.times(id);return min(b-a for a,b in zip(x,x[1:]))
# Swings: always critical, which brings rage; dodged one time in two, which opens Overpower.
# With two weapons, above the glancing blows.
RICH,DODGED,PLAIN={"mh hit":.999},{"mh hit":(.12,.999)},{"mh hit":.8,"oh hit":.8}
VM=[]
def load():
    if not VM:
        VM.append(modules.load("WARRIOR"));VM[0].execute(SETUP,name="tests/warrior.py")
    return VM[0]
def near(a,b,what,by=1e-3):assert abs(a-b)<=by*max(1,abs(b)),(what,a,"expected",b)

# A Human with nothing but his weapon: 160 + 2 x 120 Strength, and his own shout for 115 (battle_shout.go).
AP=160+2*120+115
def swing(low,speed,ap=AP):return low+ap/14*speed

def damage():
    """What each technique deals, before the armor (warrior/*.go, spell_data_auto_gen.go)."""
    arms=Fight("arms",dict(mortalStrike=1,spearingStrike=1),rolls=DODGED)
    normal=swing(150,3.3)                                                       # a two-hander counts for 3.3 s
    near(arms.hit("Mortal Strike"),1.5*(160+normal),"Mortal Strike, 160 more and 150 %")
    near(arms.hit("Overpower"),35+normal,"Overpower, 35 more")
    near(arms.hit("Spearing Strike"),.75*normal,"Spearing Strike, 75 %")
    near(arms["Rend"].dps*60/arms["Rend"].ticks,21+.02*AP,"a tick of Rend, 21 and 2 % of the attack power")
    slam=Fight("arms",dict(improvedSlam=2))
    near(slam.hit("Slam"),87+swing(150,3.6),"Slam, 87 more with the speed of the weapon")
    near(slam.hit("Main Hand"),swing(150,3.6),"a swing")
    fury=Fight("fury_2h",dict(bloodthirst=1),buffs=("windfuryTotem",),rolls={"wind":.99})
    near(fury.hit("Bloodthirst"),48+.45*AP,"Bloodthirst, 48 and 45 % of the attack power")
    near(fury.hit("Whirlwind"),normal,"Whirlwind")
    near(Fight("fury_2h",dict(bloodthirst=1),rolls=RICH).hit("Heroic Strike"),138+swing(150,3.6),"Heroic Strike, 138 more")
    near(fury.hit("Hamstring"),45,"Hamstring")
    near(Fight("fury_2h",dict(bloodthirst=1),rolls=RICH,options=dict(heroicRank9=True)).hit("Heroic Strike"),157+swing(150,3.6),"Heroic Strike from the book")
    near(Fight("fury_2h",dict(bloodthirst=1),options=dict(shoutRank7=True)).hit("Bloodthirst"),48+.45*(AP+24),"Battle Shout from the book")
    # The bonuses of the talents.
    near(Fight("fury_2h",dict(bloodthirst=1,improvedWhirlwind=2)).hit("Whirlwind"),1.3*normal,"the closest target of an improved Whirlwind")
    near(Fight("arms",dict(mortalStrike=1,twohandedWeaponSpecialization=3)).hit("Mortal Strike"),1.06*1.5*(160+normal),"Two-Handed Weapon Specialization")
    near(Fight("arms",dict(improvedRend=3))["Rend"].dps*60/Fight("arms",dict(improvedRend=3))["Rend"].ticks,1.35*(21+.02*AP),"Improved Rend")
    # A critical strike deals twice as much, a technique 2.2 times with Impale, a swing never.
    crit=Fight("arms",dict(mortalStrike=1,impale=2),usual=.999)
    near(crit.hit("Mortal Strike"),2.2*1.5*(160+normal),"Impale");near(crit.hit("Main Hand"),2*swing(150,3.6),"a critical swing")
    # Two weapons: 2.4 s for both, half the damage for the second one, up to 25 % more.
    two=Fight("fury",dict(bloodthirst=1,dualWieldSpecialization=5),(BLADE,SMALL),rolls=PLAIN)
    near(two.hit("Off Hand"),.5*1.25*swing(50,1.6),"the off hand");near(two.hit("Main Hand"),swing(100,2.6),"the main hand")
    both=two["Whirlwind"];near(both.dps*60/both.casts,swing(100,2.4)+.5*1.25*swing(50,2.4),"both weapons of a Whirlwind")
    print("Damage of eleven techniques, of both hands and of six talents OK")

def deaths():
    """Below 20 % of health, and the bonuses that last (execute.go, death_wish.go, items_weapons.go)."""
    f=Fight("fury_2h",dict(improvedExecute=2),seconds=100)
    pressed=[(t,a,b) for t,i,a,b in f.presses if i==20662]
    assert pressed and min(t for t,_,_ in pressed)>=80,"Execute waits for 20 % of health"
    # It costs 10 with the talent, then turns the rest of the rage into 15 damage a point.
    near(f["Execute"].dps*100,sum(600+15*(a-10) for _,a,_ in pressed),"Execute, 600 and 15 a point of rage")
    # A swing that lands inside the same instant gives its rage afterwards.
    assert all(b<1e-6 or b>1 for _,_,b in pressed),"the rest of the rage is spent"
    missed=Fight("fury_2h",{},seconds=100,rolls={"Execute hit":.01})
    paid=[a-b for t,i,a,b in missed.presses if i==20662]
    assert paid and all(abs(x-15)<1e-6 for x in paid),("a missed Execute keeps the rest and gets nothing back",paid)
    wish=Fight("fury_2h",dict(bloodthirst=1,deathWish=1),seconds=30)
    plain=Fight("fury_2h",dict(bloodthirst=1),seconds=30)
    near(wish.hit("Bloodthirst")/plain.hit("Bloodthirst"),1.2,"Death Wish, 20 % more for 30 s",.02)
    late=Fight("fury_2h",dict(bloodthirst=1),seconds=60,options=dict(recklessness=True))
    assert late.times(1719) and min(late.times(1719))>=45,"Recklessness waits for the last 15 s"
    assert late["Main Hand"].crits>0 and plain["Main Hand"].crits==0,"Recklessness makes every blow critical"
    # Vis'kag: 236 on average, 75 % more under a quarter of health.
    v=lambda seconds:Fight("fury",{},(17075,SMALL),seconds=seconds,rolls={"1305394mh mh":.01,"1305394mh":.01})
    a=v(80)["Fatal Wound"]
    assert a and a.hits>0
    low=(a.dps*80/a.hits)/236
    assert 1.05<low<1.35,("wounds that are deeper at the end",low)
    print("Execute, Death Wish, Recklessness and the last quarter of a fight OK")

def costs():
    """Rage paid and given back (spell_data_auto_gen.go, core/rage.go, talents_*.go)."""
    f=Fight("arms",dict(mortalStrike=1),rolls=DODGED)
    # A swing in the same instant can give rage back before the press is over: the cost is the largest difference.
    paid=lambda f,id:max(f.costs(id))
    near(paid(f,21553),30,"Mortal Strike");near(paid(f,11585),5,"Overpower");near(paid(f,11574),10,"Rend")
    g=Fight("fury_2h",dict(bloodthirst=1),buffs=("windfuryTotem",),rolls={"wind":.99})
    near(paid(g,23894),30,"Bloodthirst");near(paid(g,1680),25,"Whirlwind");near(paid(g,7373),10,"Hamstring")
    near(paid(Fight("fury_2h",dict(bloodthirst=1,focusedRage=3)),23894),27,"Focused Rage")
    near(paid(Fight("arms",dict(mortalStrike=1,focusedRage=3)),21553),27,"Focused Rage on Mortal Strike")
    # A technique that does not land gives 80 % of its cost back, a Whirlwind nothing.
    m=Fight("arms",dict(mortalStrike=1),rolls={"Mortal Strike hit":.01})
    assert m["Mortal Strike"].miss==m["Mortal Strike"].casts>3 and {round(n,3) for _,n,_ in m.gains}>={24.0},"80 % of 30 back"
    near(max(m.costs(21553)),6,"a missed Mortal Strike costs 6")
    w=Fight("fury_2h",{},rolls={"Whirlwind hit":.01});near(paid(w,1680),25,"a missed Whirlwind costs 25")
    # Rage of a landed swing by the speed of its weapon, twice as much on a critical one (rage.go).
    near(max(n for _,n,_ in Fight("arms",{}).gains),4.5*3.6,"4.5 a second of a two-hander")
    near(max(n for _,n,_ in Fight("arms",{},rolls={"mh hit":.999}).gains),2*4.5*3.6,"twice on a critical strike")
    two=Fight("fury",{},(BLADE,SMALL),rolls=PLAIN);given={round(n,3) for _,n,_ in two.gains}
    assert {round(3.46*2.6,3),round(3.46*1.6/2,3)}<=given,(given,"3.46 a second of a one-hander, half of it for the off hand")
    more=Fight("fury",dict(dualWieldSpecialization=5),(BLADE,SMALL),rolls=PLAIN);assert round(3.46*1.6/2*1.5,3) in {round(n,3) for _,n,_ in more.gains},"half as much again with the talent"
    # Bloodrage: 10, then 1 a second for ten seconds. Anger Management: 1.5 every five seconds. Unbridled Wrath: 1.
    b=Fight("arms",dict(angerManagement=1),seconds=90)
    assert [round(t,3) for t,n,_ in b.gains if abs(n-1.5)<1e-6]==[5.0*k for k in range(1,19)],"1.5 every 5 s"
    at=b.times(2687)[0];ticks=[t-at for t,n,_ in b.gains if abs(n-1)<1e-6 and at<t<=at+10.001]
    assert [round(x,3) for x in ticks]==[1.0*k for k in range(1,11)] and any(abs(n-10)<1e-6 and abs(t-at)<1e-6 for t,n,_ in b.gains),"Bloodrage"
    near(b.gap(2687) if len(b.times(2687))>1 else 60,60,"Bloodrage every minute")
    wrath=Fight("arms",dict(unbridledWrath=5),rolls={"wrath mh":.59});none=Fight("arms",dict(unbridledWrath=5),rolls={"wrath mh":.61})
    ones=lambda f:sum(abs(n-1)<1e-6 for _,n,_ in f.gains)
    assert ones(wrath)-ones(none)==wrath["Main Hand"].hits+wrath["Heroic Strike"].hits if wrath.r.abilities["Heroic Strike"] else ones(wrath)-ones(none)==wrath["Main Hand"].hits,"60 % of the blows"
    print("Costs, what a miss gives back, rage of the swings and of four talents OK")

def clocks():
    """Cooldowns, stances, the next swing (core/gcd.go, stances.go, heroic_strike_cleave.go, slam.go)."""
    f=Fight("fury_2h",dict(bloodthirst=1),seconds=180)
    assert f.gap(23894)>=6-1e-6 and f.gap(1680)>=10-1e-6 and f.gap(2458)>=1-1e-6,"cooldowns"
    assert Fight("fury_2h",dict(improvedWhirlwind=2),seconds=180).gap(1680)<9,"two seconds less with the talent"
    d=Fight("arms",dict(mortalStrike=1,spearingStrike=1),seconds=180,rolls=DODGED)
    assert d.gap(21553)>=6-1e-6 and 5-1e-6<=d.gap(11585)<5.6 and d.gap(1310222)>=15-1e-6,"cooldowns of the arms"
    assert not Fight("arms",dict(mortalStrike=1)).times(11585),"no dodge, no Overpower"
    assert Fight("arms",dict(mortalStrike=1,bloodthrill=2),rolls={"bloodthrill":.19}).times(11585),"Bloodthrill opens it on a bleeding target"
    assert not Fight("arms",dict(mortalStrike=1,bloodthrill=2),rolls={"bloodthrill":.21}).times(11585),"one blow in five"
    # A stance keeps ten rage, five more a rank.
    for rank in (0,1,3):
        s=Fight("fury_2h",dict(bloodthirst=1,improvedTacticalMastery=rank),seconds=120,rolls=DODGED)
        kept=[(a,b) for _,i,a,b in s.presses if i in (2457,2458)]
        assert kept and all(abs(b-min(a,10+5*rank))<1e-6 for a,b in kept),(rank,kept[:3])
    # Slam: half a second and five seconds less with its talent. Without it both hands wait, then start again (tests/swings.py).
    assert 10-1e-6<=Fight("arms",dict(improvedSlam=2),seconds=120).gap(11605)<13,"Slam every 10 s"
    fast,slow=Fight("arms",dict(improvedSlam=2),seconds=120),Fight("arms",{},seconds=120)
    swings=lambda f:sum((f.r.abilities[n].casts if f.r.abilities[n] else 0) for n in ("Main Hand","Heroic Strike"))
    assert swings(fast)==int((120-.052381)/3.6)+1,"swings go on during a talented Slam"
    assert swings(slow)<swings(fast) and slow["Slam"].casts>4,"they wait during the other one"
    # Flurry: three swings 30 % faster after a critical strike.
    quick=Fight("fury_2h",dict(flurry=3),seconds=60,rolls=RICH)
    assert swings(quick)==int((60-.052381)/(3.6/1.3))+1,("swings under Flurry",swings(quick))
    # Reckless Swings gives five rage to each of the next four blows, every fifteen seconds.
    r=Fight("fury",dict(recklessSwings=1),(BLADE,SMALL),seconds=55,rolls=PLAIN)
    assert r.gap(1329555)>=15-1e-6 and sum(abs(n-5)<1e-6 for _,n,_ in r.gains)==4*(len(r.times(1329555))+1),"four charges"
    # The lesser techniques wait for the main one only when it is known (apl_values_operators.go drops the question).
    for style,talents in (("fury",dict()),("fury",dict(bloodthirst=1)),("fury_2h",dict())):
        f=Fight(style,dict(talents,spearingStrike=1),(BLADE,SMALL) if style=="fury" else (AXE,),seconds=90,rolls=RICH,buffs=("windfuryTotem",))
        assert f.times(7373) and f.times(1310222),(style,talents,"Hamstring and Spearing Strike without Bloodthirst")
    print("Cooldowns, stances, Slam, Flurry, Overpower and Reckless Swings OK")

def wounds():
    """Deep Wounds, swords, several targets (talents_arms.go, whirlwind.go, heroic_strike_cleave.go)."""
    f=Fight("arms",dict(deepWounds=3),seconds=120,rolls={"mh hit":.999},options=dict(dance=False))
    blows=f["Main Hand"].crits
    whole=blows*.6*150
    assert whole-.6*150*4<=f["Deep Wounds"].dps*120<=whole+1e-6,("60 % of the weapon's average for each critical strike",f["Deep Wounds"].dps*120,whole)
    s=Fight("arms",dict(weaponmaster=5),(SWORD,),rolls={"sword mh":.049});n=Fight("arms",dict(weaponmaster=5),(SWORD,),rolls={"sword mh":.051})
    assert s["Extra Attack: Weaponmaster"].casts>10 and not n.r.abilities["Extra Attack: Weaponmaster"],"one more swing in twenty with a sword"
    assert Fight("arms",dict(weaponmaster=5)).p.crit==n.p.crit
    five=Fight("fury_2h",dict(bloodthirst=1),target=dict(count=5),rolls=RICH)
    w=five["Whirlwind"];near((w.hits+w.crits)/w.casts,4,"Whirlwind hits four targets")
    c=five["Cleave"];near((c.hits+c.crits)/c.casts,2,"Cleave hits two");near(c.dps*60/(c.hits+c.crits),50+swing(150,3.6),"Cleave, 50 more")
    sweep=Fight("arms",dict(mortalStrike=1,sweepingStrikes=1),target=dict(count=2),seconds=30)
    k=sweep["Sweeping Strikes"];assert k and 1<=k.hits+k.crits<=5*k.casts,"five strikes on the next target"
    # A wound opened by a weapon is a strike of the main hand (shared_utils.go, weaponProcStrikeMask): Cruelty helps it, and
    # after a white swing it rolls the effects of that hand once more. Its own roll says what becomes of it.
    chance=.95*2.6/60
    opened=lambda x,**t:Fight("fury",t,(17075,SMALL),rolls=dict(PLAIN,**{"1305394mh mh":chance*x}))["Fatal Wound"]
    edge=lambda **t:next(x/100 for x in range(50,100) if opened(x/100,**t).crits)
    assert abs(edge()-edge(cruelty=5)-.05)<.011,("Cruelty and a wound",edge(),edge(cruelty=5))
    # Gift of Arthas adds eight to each blow before a critical strike doubles it.
    gift=lambda x:Fight("fury",{},(11744,SMALL),rolls=dict(PLAIN,**{"16433mh mh":3.2*load().globals().DeltaSimCatalog["items"][11744].speed/60*x}),target=dict(giftOfArthas=True))
    near(gift(.5).hit("Wound"),35+8,"a wound and the eight");near(gift(.999).hit("Wound"),2*(35+8),"twice both")
    f=Fight("fury",{},(17075,SMALL),rolls=dict(PLAIN,**{"1305394mh mh":chance*.5}))
    landed=lambda n:(f.r.abilities[n].hits+f.r.abilities[n].crits+(f.r.abilities[n].glance or 0)) if f.r.abilities[n] else 0
    blows=sum(landed(n) for n in ("Main Hand","Heroic Strike","Execute","Overpower","Slam"))+landed("Whirlwind")/2+f["Rend"].casts-f["Rend"].miss-f["Rend"].dodge
    assert landed("Main Hand")>10 and landed("Fatal Wound")==blows+landed("Main Hand"),("once more after a white swing",landed("Fatal Wound"),blows,landed("Main Hand"))
    # A bleed rolls for itself: it can miss and be dodged like a blow (applyDotIfLanded).
    for x,lands in ((.02,False),(.12,False),(.5,True)):
        bleed=Fight("fury_2h",{},(2291,),rolls=dict(RICH,**{"17153mh mh":3.6/60*x}))
        r=bleed["Kang the Decapitator"];assert (r.miss+r.dodge>3)==(not lands) and (r.ticks>0)==lands,(x,r.miss,r.dodge,r.ticks)
    # A new application starts the ticks again (dot.go, Apply): a poison put on by every blow hardly ever ticks.
    speed=load().globals().DeltaSimCatalog["items"][12969].speed
    poison=lambda x:Fight("fury_2h",dict(bloodthirst=1),(12969,),rolls=dict(RICH,**{"17196mh mh":x}))["Seeping Willow"].ticks
    often,seldom=poison(2.1*speed/60*.6),poison((2.1*speed/60*.6,)+(.9,)*7)
    assert often<seldom and often<60/2*.6,("ticks",often,seldom)
    # A spell misses by the levels alone, 17 % of the time here: a point of skill with the weapon changes nothing.
    fire=lambda x:Fight("fury_2h",{},(2915,),rolls=dict(RICH,**{"16415mh mh":3.8/60*x}))["Fireball"]
    assert fire(.165).miss and not fire(.165).hits and fire(.175).hits and not fire(.175).miss,"the miss of a spell"
    # A blow of another school that always hits, with the talent for two hands (Warblade of Caer Darrow).
    cold=Fight("fury_2h",dict(twohandedWeaponSpecialization=3),(13982,),rolls={"mh hit":.7,"1298499 mh":.5});w=cold["Warblade of Caer Darrow"]
    near(w.dps*60/w.hits,27.5*1.06,"Warblade of Caer Darrow, 6 % more with the talent")
    print("Deep Wounds, swords, wounds, bleeds, poisons and several targets OK")

FILES=("warrior_refs","warrior_varied_refs","warrior_multi_refs","warrior_habits_refs","warrior_pieces_refs","warrior_talents_refs")
def dressed(vm,x):
    """The sheet of a reference case."""
    g=vm.globals();M=g.DeltaSimProfiles
    index={(b.style,b.tier):i for i,b in g.DeltaSimClasses.active.builds.items() if b.style}
    b=M.preset(index[x["Name"],"bis" if x["GearName"]=="bis" else "pre"],x["Buffed"],x["Race"])
    for slot,v in zip(M.slots.values(),x["Gear"]["items"]):b.gear[slot],b.ench[slot]=v.get("id"),v.get("enchant")
    for k,v in (x.get("Consumables") or {}).items():
        if k.endswith("Imbue_id"):b.stones[16 if k[0]=="m" else 17]=v
        else:
            for i in v if isinstance(v,list) else (v,):b.consumes[i]=True
    b.talents=g.DeltaSimCharacter.ParseTalentString(x["Talents"]);b.loose,b.options.style=True,x["Name"]
    return b
def sheets():
    """The character of every reference case: strength, agility, stamina, health, power, hit, critical strikes, speed."""
    vm=load();M=vm.globals().DeltaSimProfiles;n=0
    for name in FILES:
        for x in json.loads(Path("tests/%s.json"%name).read_text(encoding="utf-8")):
            p=M.build(dressed(vm,x),vm.table_from(dict(duration=x["Duration"],durationVariation=0)))
            assert not p.error,(name,x["GearName"],p.error)
            s,q=x["Stats"],x["Pseudo"]
            # The reference counts his own shout and Berserker Stance on the sheet, the engine during the fight.
            want=dict(strength=s[0],agility=s[1],stamina=s[2],ap=s[14]-(0 if x["Buffed"] else 115),hit=q[12],spellHit=q[13],crit=q[14]-3,spellCrit=q[15]-3,expertise=q[27],armorPen=s[20],
                flatPhysicalDamage=s[37],hasteMult=1+q[20]/100,maxHealth=s[29])
            # The axes of a Weaponmaster are counted for each hand, in the fight.
            axe=x["Name"]=="arms" and p.mh.type in ("Axe","Polearm") and (p.talents.weaponmaster or 0)
            if axe:want["crit"]-=axe
            wrong={k:(p[k],v) for k,v in want.items() if abs(p[k]-v)>1e-6}
            assert not wrong,(name,x["Name"],x["GearName"],x["Race"],wrong);n+=1
    print(n,"characters of the reference, thirteen numbers each, to the last digit OK")

def partial():
    """What is not counted is said, and nothing else is."""
    vm=load()
    vm.execute("""
local M,db,class=DeltaSimProfiles,DeltaSimCatalog,DeltaSimClasses.active
local function sheet(gear) local b=M.preset(3,true,"Human");for slot,id in pairs(gear) do b.gear[slot]=id end;return M.build(b,DeltaSimDB) end
for id in pairs(class.missing) do assert(M.partialItem(id),id) end
for id in pairs(class.effects) do if not DeltaSimEffectInfo.rate[id] then assert(not M.partialItem(id),id) end end
assert(not M.partialItem(17075) and not M.partialItem(12640))
-- What the Rogue's table says of a two-hander or of a drink that only harms is put right for him (tools/warrior_effects.py).
local I=DeltaSimItems.items
assert(I[12790].procs[1].ppm==.5 and I[13053].procs[1].ppm==.95 and I[12791].procs[1].dot.tick==28 and #I[13952].procs==2)
assert(not I[15873] and not M.partialItem(15873))
-- The sheet with so many pieces of a set, each in a slot of its own.
local function wearing(id,n,mob)
 local b,ids,used=M.preset(3,true,"Human"),{},{}
 for item,i in pairs(db.items) do if i.set==id then ids[#ids+1]=item end end
 table.sort(ids)
 for _,item in ipairs(ids) do for _,s in ipairs(M.slots) do
  if n>0 and not used[s] and M.fits(db.items[item],s) then b.gear[s]=item;used[s]=true;n=n-1;break end
 end end
 assert(n==0,id)
 local d={duration=180,durationVariation=0,target=M.copy(M.target)};d.target.mob=mob
 return M.build(b,d)
end
local function warned(id,n) for _,w in ipairs(wearing(id,n).warnings) do if w:find(db.setNames[id],1,true) then return true end end return false end
-- A set that the engine knows says nothing. A bonus that it leaves out is said from the piece that brings it, and so is
-- a bonus that depends on a craft.
for id in pairs(class.setEffects) do assert(db.sets[id],"set "..id) end
for id in pairs(class.sets) do assert(db.sets[id]) end
for _,q in ipairs({{163,4},{261,4}}) do assert(warned(q[1],q[2]) and not warned(q[1],q[2]-1),q[1]) end
for _,q in ipairs({{421,3},{442,2}}) do assert(not db.sets[q[1]] and warned(q[1],q[2]) and not warned(q[1],1),q[1]) end
for _,q in ipairs({{161,4},{189,5},{2102,5},{1,5},{123,5},{2136,5},{474,5},{496,5},{523,8}}) do assert(not warned(q[1],q[2]),q[1]) end
-- Attack power against one kind of creature, from the piece that brings it.
for _,q in ipairs({{2102,4,6,36},{161,3,6,15},{163,3,8,30},{261,2,6,30}}) do
 local id,n,mob,ap=unpack(q)
 assert(math.abs(wearing(id,n,mob).ap-wearing(id,n).ap-ap)<1e-9 and wearing(id,n-1,mob).ap==wearing(id,n-1).ap,id)
end
""")
    print("Pieces and sets that are not counted are named, the others are silent OK")

if __name__=="__main__":
    names=[a for a in sys.argv[1:] if a in globals()] or ["damage","deaths","costs","clocks","wounds","sheets","partial"]
    for name in names:globals()[name]()
    print("Warrior OK")
