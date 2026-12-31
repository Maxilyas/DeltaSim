"""The effects of the pieces that a Rogue wears: each rule of the reference on a fight whose luck is fixed.

    python tests/rogue.py                  everything
    python tests/rogue.py wounds clocks    only these

Every draw of a purpose gives the same number, or the same few in turn, so that an effect always goes off, misses or
crits. The character wears two weapons made for the test, without any statistic, and the target has no armor. The place
in the reference is beside each rule (revision in DeltaSim/Catalog.lua). How close each piece is, played alone, is
measured by tests/rogue_check.py, whole fights by tests/check.py."""
import sys
import modules

EDGE,SMALL,KNIFE,HEAVY=990001,990002,990003,990004
SETUP=r"""
local db=DeltaSimCatalog.items
db[990001]={name="Edge",kind=13,hand=2,wt="Sword",speed=2.5,low=50,high=150,stats={},ilvl=60,q=3,phase=1}
db[990002]={name="Small",kind=13,hand=2,wt="Sword",speed=1.6,low=30,high=70,stats={},ilvl=60,q=3,phase=1}
db[990003]={name="Knife",kind=13,hand=2,wt="Dagger",speed=1.6,low=30,high=70,stats={},ilvl=60,q=3,phase=1}
-- The first one with ten more damage a blow.
db[990004]={name="Heavy",kind=13,hand=2,wt="Sword",speed=2.5,low=50,high=150,stats={phys=10},ilvl=60,q=3,phase=1}
local E,M=DeltaSimEngine,DeltaSimProfiles
local streams=E.Streams
function play(b,set,rolls,usual)
 -- The engine reads a stream once for each draw.
 local drawn={}
 E.Streams=function()
  return setmetatable({},{__index=function(_,name)
   local q=rolls[name] or name:find("damage") and rolls.damage or usual
   if type(q)~="table" then return q end
   drawn[name]=(drawn[name] or 0)+1;return q[(drawn[name]-1)%#q+1]
  end,__newindex=function() end})
 end
 local p=M.build(b,set);assert(not p.error,p.error)
 local r=E.Run(p,1,7)
 E.Streams=streams
 return r,p
end
"""
VM=[]
def load():
    if not VM:VM.append(modules.load("ROGUE"));VM[0].execute(SETUP,name="tests/rogue.py")
    return VM[0]
class Fight:
    """One fight. rolls: {stream: a number between 0 and 1, or several in turn}; the others give `usual`, which sets nothing off."""
    def __init__(self,talents=None,weapons=(EDGE,SMALL),seconds=60,rolls=None,usual=.9,gear=None,ench=None,stones=None,poisons=None,buffs=(),consumes=(),target=None,options=None):
        g=load().globals()
        t=lambda d:load().table_from({k:t(v) if isinstance(v,dict) else v for k,v in d.items()})
        worn=dict(zip((16,17),weapons));worn.update(gear or {})
        b=dict(gear=worn,ench=ench or {},suffix={},talents=talents or {},options=dict(options or {}),buffs={k:True for k in buffs},consumes={k:True for k in consumes},
            stones=stones or {},poisons=poisons or {},race="Human")
        # The state of a stream whose next draw is u, whatever was drawn before.
        mod,mul=int(g.DeltaSimEngine.MOD),int(g.DeltaSimEngine.MUL);back=pow(mul,-1,mod)
        state=lambda u:load().table_from([state(x) for x in u]) if isinstance(u,tuple) else round(u*mod)*back%mod
        self.seconds=seconds
        self.r,self.p=g.play(t(b),t(dict(duration=seconds,durationVariation=0,target=dict(dict(level=63,armor=0),**(target or {})))),
            t({k:state(v) for k,v in dict(dict(damage=.5),**(rolls or {})).items()}),state(usual))
    def get(self,name,key):
        a=self.r.abilities[name];return (a[key] or 0) if a else 0
    def landed(self,name):return self.get(name,"hits")+self.get(name,"crits")+self.get(name,"glance")
    def hit(self,name):
        """Average damage of what landed."""
        return self.r.abilities[name].dps*self.seconds/self.landed(name)
    def tick(self,name):return self.r.abilities[name].dps*self.seconds/self.get(name,"ticks")
def near(a,b,what,by=1e-3):assert abs(a-b)<=by*max(1,abs(b)),(what,a,"expected",b)
def speed(id):return load().globals().DeltaSimCatalog["items"][id].speed
DEADLY,INSTANT=dict(kind="DP",rank=4),dict(kind="IP",rank=6)
# Swings: above the glancing blows, they land without a critical strike.
PLAIN={"mh hit":.8,"oh hit":.8}


def poisons():
    """A poison is a proc of the weapon: it misses by the levels alone, and nothing worn hears it but Wrath of Cenarius."""
    chance=lambda x:Fight(poisons=dict(oh=INSTANT),rolls=dict(PLAIN,**{"poison oh":.2*x}))
    one=chance(.5);assert one.landed("Instant Poison")==one.get("Off Hand","hits")+one.landed("Shank"),"one poison in five blows of the off hand"
    # 17 % at three levels, whatever the skill with the weapon (Mugger's Belt), and the hit of the character takes from it.
    for gear in ({},{6:18505}):
        for x,lands in ((.165,False),(.175,True)):
            f=Fight(weapons=(EDGE,KNIFE),gear=gear,poisons=dict(oh=INSTANT),rolls=dict(PLAIN,**{"poison oh":.2*x}))
            assert (f.landed("Instant Poison")>0)==lands and (f.get("Instant Poison","miss")>0)!=lands,(gear,x)
    # Everything that listens to spells, with luck that would always set it off. The runewood brooch hears the blows of its
    # wearer against one family only.
    heard=dict(poisons=dict(mh=INSTANT,oh=DEADLY),rolls=dict(PLAIN,**{"poison mh":.1,"poison oh":.1}),usual=.0001)
    bare={k for k in Fight(**heard).r.abilities}
    for slot,id in ((13,22268),(13,269741),(1,5028)):
        more={k for k in Fight(gear={slot:id},**heard).r.abilities}-bare
        assert not more,(id,more)
    ring=Fight(gear={11:21190},**heard)
    assert ring.get("Wrath of Cenarius","casts")>20,"Wrath of Cenarius can proc from procs"
    print("Poisons: their miss, and who hears them OK")

def wounds():
    """The wound of a weapon is a strike of the main hand (shared_utils.go, weaponProcStrikeMask)."""
    chance=.95*speed(17075)/60
    # One wound at the first swing. Weapon and attack power are left out, and what the target takes more is in.
    once=(chance*.5,)+(.99,)*500
    f=Fight(weapons=(17075,SMALL),rolls=dict(PLAIN,**{"1305394mh mh":once}),target=dict(giftOfArthas=True))
    near(f.hit("Fatal Wound"),236+8,"a wound, and the eight of the Gift of Arthas")
    # Deeper in the last quarter of the fight.
    deeper=load().globals().DeltaSimEngine.wounds.fatal[1305394]
    ends=Fight(weapons=(17075,SMALL),rolls=dict(PLAIN,**{"1305394mh mh":(.99,)*38+(chance*.5,)+(.99,)*500}))
    near(ends.hit("Fatal Wound"),236*deeper,"a wound of the last quarter")
    # After a white swing of the main hand it rolls once more what the hand carries: the same wound, and the enchant.
    f=Fight(weapons=(17075,SMALL),rolls=dict(PLAIN,**{"1305394mh mh":chance*.5}))
    yellow=sum(f.landed(k) for k in ("Sinister Strike","Eviscerate"))+f.get("Garrote","casts")
    assert f.landed("Fatal Wound")==yellow+2*f.landed("Main Hand"),("once more after a white swing",f.landed("Fatal Wound"),yellow,f.landed("Main Hand"))
    g=Fight(weapons=(17075,SMALL),ench={16:803},rolls=dict(PLAIN,**{"1305394mh mh":chance*.5,"13897mh mh":6*speed(17075)/60*.5}))
    assert g.landed("Fiery Weapon")==yellow+2*g.landed("Main Hand"),"the enchant of that hand"
    # It misses and is dodged like a blow, a bleed too. A new one starts the ticks again (dot.go, Apply).
    for x,what in ((.02,"miss"),(.12,"dodge")):
        f=Fight(weapons=(12791,SMALL),rolls=dict(PLAIN,**{"1300787mh mh":1.95*speed(12791)/60*x}))
        assert f.get("Rend",what)>5 and not f.get("Rend","ticks"),what
    bleed=lambda *x:Fight(weapons=(12791,SMALL),rolls=dict(PLAIN,**{"1300787mh mh":tuple(1.95*speed(12791)/60*v for v in x)}))
    often,seldom=bleed(.5),bleed(.5,*(3,)*30)
    near(seldom.tick("Rend"),28,"a tick of the Barman Shanker");assert often.get("Rend","ticks")<seldom.get("Rend","ticks")*4
    # A thrown weapon is never dodged (Thornspike).
    thorn=lambda x:Fight(weapons=(6681,SMALL),rolls=dict(PLAIN,**{"1293183mh mh":2.05*speed(6681)/60*x}))
    assert thorn(.12).landed("Thornspike") and not thorn(.12).get("Thornspike","dodge") and thorn(.02).get("Thornspike","miss")
    print("Wounds: their damage, their misses, what they set off OK")

def buffs():
    """A buff starts 10 ms after the blow that grants it (aura_helpers.go, TriggerImmediately)."""
    # Crusader and Windfury Totem at the same swing: the strike of the totem is without the 100 Strength.
    wind=dict(weapons=(EDGE,SMALL),buffs=("windfuryTotem",),options=dict(useSnD=False),usual=.95)
    at=dict(PLAIN,**{"wind":(.1,)+(.95,)*99,"wind damage":.5})
    a=Fight(rolls=at,**wind);b=Fight(ench={16:1900},rolls=dict(at,**{"20007mh mh":.01}),**wind)
    assert b.get("Holy Strength","casts")>10;near(b.hit("Windfury Totem"),a.hit("Windfury Totem"),"the same strike of the totem")
    # Felstriker starts with the blow, here the technique of the first instant, and lasts 3.01 s: the first swing and the one
    # 1.7 s later are critical, not the one after.
    f=Fight(weapons=(12590,EDGE),seconds=6,options=dict(useSnD=False),rolls=dict(PLAIN,**{"first swing":.001,"16551mh mh":(.5*speed(12590)/60*.5,)+(.99,)*99}))
    assert f.get("Main Hand","crits")==2,("two swings under Felstriker",f.get("Main Hand","crits"))
    print("Buffs: when they start, how long Felstriker lasts OK")

def uses():
    """Oils, potions, explosives and creatures."""
    oil=lambda id,x:Fight(stones={16:id},rolls=dict(PLAIN,**{"%d mh"%{3824:350026,3829:350027}[id]:x}))
    streams=lambda id:[k for k in Fight(stones={16:id},rolls=PLAIN,usual=.01).r.abilities if "Oil" in k]
    assert streams(3824)==["Shadow Oil"] and streams(3829)==["Frost Oil"]
    snd=dict(options=dict(useSnD=True))
    # Every three seconds the oil casts its spell again, which rolls each time.
    f=Fight(consumes=(8956,),rolls=dict(PLAIN,immolation=.5),**snd);n=f.landed("Oil of Immolation")
    assert 15<=n<=20 and not f.get("Oil of Immolation","ticks");near(f.hit("Oil of Immolation"),50,"a pulse of the oil")
    assert not Fight(consumes=(8956,),rolls=dict(PLAIN,immolation=.01),**snd).landed("Oil of Immolation")
    assert not Fight(consumes=(250953,),rolls=dict(PLAIN,potion=.9999),**snd).get("Dragonfire Potion","crits"),"this potion never crits"
    # A boss is immune to what stuns, damage included (spell_result.go, missesImmune).
    for id,level,thrown in ((15993,63,False),(15993,62,True),(18641,63,True)):
        f=Fight(consumes=(id,),target=dict(level=level),rolls=PLAIN,**snd)
        name=load().globals().DeltaSimCatalog.consumes[id].name
        assert bool(f.r.abilities[name] and f.get(name,"casts"))==thrown and any("boss" in w for w in f.p.warnings.values())==(not thrown),(id,level)
    # The Battle Chicken: one damage a swing, a hundred more and twice the speed for ten seconds, every 15 to 30 seconds.
    c=Fight(gear={13:10725},seconds=90,rolls=dict(PLAIN,**{"13166 hit":.8,"13166 skill":.5}),**snd)
    # Four of them in 90 s when it waits as long as it can on average, quickened by its squawk: 39 furious swings.
    assert 3500<=c.r.abilities["Gnomish Battle Chicken"].dps*90<=4300,c.r.abilities["Gnomish Battle Chicken"].dps
    print("Oils, potions, explosives and the Battle Chicken OK")

def damage():
    """The flat damage of the character takes his own multipliers, what the target takes more does not (spell_result.go)."""
    # The talent for the off hand, with points that change nothing else here.
    skilled=dict(LightningReflexes=5,CoupDeGrace=3,EfficientStrikes=2,Deflection=3,ImprovedSprint=2,Endurance=2,Composure=2,ImprovedKick=2,DualWieldSpecialization=2)
    alone=None
    for talents in ({},skilled):
        play=lambda **k:Fight(talents=talents,options=dict(useSnD=False),rolls=PLAIN,**k)
        base,gift,heavy=play(),play(target=dict(giftOfArthas=True)),play(weapons=(HEAVY,SMALL))
        alone=alone or base
        for hand in ("Main Hand","Off Hand"):
            assert base.p.ap==alone.p.ap
            near(gift.hit(hand)-base.hit(hand),8,"the eight of the Gift of Arthas, "+hand)
            # Half the weapon in the off hand, then the ten, and the talent on all of it.
            near(heavy.hit(hand)-base.hit(hand),10*base.hit(hand)/alone.hit(hand),"ten more damage a blow, "+hand)
    assert base.hit("Off Hand")>1.05*alone.hit("Off Hand")
    print("Flat damage and the Gift of Arthas OK")

def clocks():
    """When the first swings come, and the technique kept for the end of its cooldown (spell_queueing.go)."""
    swings=lambda x:Fight(seconds=180,options=dict(useSnD=False),rolls=dict(PLAIN,**{"first swing":x})).get("Main Hand","casts")
    assert swings(.5)==72 and swings(.001)==73,("a sword of 2.5 seconds",swings(.5),swings(.001))
    print("The first swings OK")

def order():
    """While the global cooldown runs, only an explosive goes: what has none of its own waits for it (apl_actions_casting.go)."""
    went=load().eval("""function(rounds)
 local went,known={},setmetatable({},{__index=function() return true end})
 local cast=setmetatable({},{__index=function(_,id) return function() went[#went+1]=id;return true end end})
 local seed=7
 local function draw(n) seed=seed*48271%2147483647;return seed%n end
 local free,locked=0,0
 for _=1,rounds do
  local talents={}
  for _,name in ipairs{"ColdBlood","Premeditation","Preparation","AdrenalineRush","BladeFlurry","GhostlyStrike","DeathMark","Hemorrhage","SerratedBlades"} do
   if draw(2)==1 then talents[name]=draw(5)+1 end
  end
  local c={profile={sets={}},talents=talents,known=known,useSnD=draw(2)==1,useVanishGarrote=draw(2)==1,ruptureMode=draw(3)}
  local go,hold=DeltaSimAPL(c,cast,function(a) went[#went+1]=a;return true end,function() return 30 end,function() return false end)
  local s={10+draw(40),draw(101),draw(6),draw(150),draw(2)==1}
  -- Eleven ends of effects, then nine cooldowns, about the present time.
  for i=6,25 do s[i]=draw(80) end
  for k in pairs(went) do went[k]=nil end
  hold(unpack(s,1,25));locked=locked+#went
  for k in pairs(went) do went[k]=nil end
  go(unpack(s,1,25));free=free+#went
 end
 return free,locked
end""")
    free,locked=went(400)
    assert free>200 and locked==0,("techniques of the list, free and while the global cooldown runs",free,locked)
    print("The global cooldown holds the whole list OK")

def worn(set,n):
    """n pieces of a set, one per slot."""
    f=load().eval("""function(id,n) local o,M={},DeltaSimProfiles
 for i,x in pairs(DeltaSimCatalog.items) do if x.set==id and x.kind~=13 then for _,s in ipairs(M.slots) do if n>0 and not o[s] and M.fits(x,s) then o[s]=i;n=n-1;break end end end end
 return n==0 and o end""")
    return dict(f(set,n).items())
def sets():
    """The bonuses that change a fight (item_sets.go of the reference)."""
    blow=dict(PLAIN,**{"1292029 mh":.02,"1292029 oh":.02})
    four,three=(Fight(gear=worn(161,n),options=dict(useSnD=False),rolls=blow) for n in (4,3))
    near(four.tick("Devious Strike"),15,"a tick of Defias Leather");assert not three.r.abilities["Devious Strike"]
    kiss=lambda w:Fight(weapons=w,options=dict(useSnD=False),rolls=dict(PLAIN,**{"17333 mh":.01,"17333 oh":.01}),target=dict(armor=1000))
    # 100 armor less for ten seconds, renewed by every blow.
    pair=kiss((13218,13183));assert pair.get("Spider's Kiss","casts")>20
    bone=lambda n:Fight(gear=worn(524,n),seconds=120,rolls=dict(PLAIN,**{"sinister hit":.9999}))
    assert bone(4).get("Sinister Strike","casts")>bone(2).get("Sinister Strike","casts"),"five energy for each critical strike"
    print("Set bonuses OK")

if __name__=="__main__":
    for name in [a for a in sys.argv[1:] if a in globals()] or ["poisons","wounds","buffs","uses","damage","clocks","order","sets"]:globals()[name]()
    print("Rogue OK")
