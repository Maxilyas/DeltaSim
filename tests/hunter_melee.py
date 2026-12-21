"""F1 · Melee Survival Hunter against several targets, checked against rules read in WoWSims Forever.

    python tests/hunter_melee.py

Read-only: it replays Lua fights and compares them with tests/multi_refs.json. What it pins down, with
the place in the reference each rule comes from (revision in RogueSim/Catalog.lua):

1. Five targets or more open with Volley from the pull range and nothing is cast under its channel
   (melee.apl, volley.go). The reference traces at eight targets show the first Serpent Sting when the
   channel ends, 5.94 s.
2. The walk in that follows starts with Rapid Fire, so it stops for an Auto Shot every 1.4 s and not every
   2 s (core/attack.go; traces: shots at 6.36, 7.81, 9.25 s).
3. Arcane Shot is cast on the way in only if the hunter still stands in shot range at that global cooldown.
   Without it 490 mana are left after the second Explosive Trap and a second Volley follows at about 30 s:
   11 of 24 reference fights, and 85 DPS of Volley on average for 56 from one cast.
4. The sortie for Serpent Sting is read at every look while Strider Kick's run speed lasts, so a sting that
   runs out during those 3 s is renewed (trace at two targets: kick at 14.99 s, sting at 16.76 s). Three
   stings a fight at two targets, two at one.
"""
import json,statistics,sys
from pathlib import Path
import modules

HOOK=r"""
local F=RogueSimClasses.active.combat.fight
local spend,hit=F.spend,F.hit
LOG={}
F.spend=function(self,a)
 local ok=spend(self,a)
 if ok and a>0 then LOG[#LOG+1]=string.format("spend %.3f %.0f",self.t,a) end
 return ok
end
F.hit=function(self,name,...)
 if name=="Auto Shot" then LOG[#LOG+1]=string.format("shot %.3f 0",self.t) end
 return hit(self,name,...)
end
"""
VOLLEY,TRAP,STING,ARCANE=490,520,230,189

def fights(vm,g,targets,count):
    M,E=g.RogueSimProfiles,g.RogueSimEngine
    presets={(b.style,b.tier):i for i,b in g.RogueSimClasses.active.builds.items()}
    b=M.preset(presets["sv_melee","pre"],True,"Human")
    target=dict(M.copy(M.target).items())
    if targets>1:target["count"]=targets
    p=M.build(b,vm.table_from(dict(duration=180,durationVariation=0,target=vm.table_from(target))))
    assert not p.error,p.error
    out=[]
    for seed in range(1,count+1):
        vm.execute("LOG={}")
        E.Run(p,1,seed)
        rows=[line.split() for line in g.LOG.values()]
        out.append([(kind,float(t),int(a)) for kind,t,a in rows])
    return p,out

def spent(fight,amount):
    return [t for kind,t,a in fight if kind=="spend" and a==amount]

def impact_boundaries():
    # Keep launch, arming and first tick distinct, including the last projectile in flight.
    vm=modules.load("HUNTER")
    vm.execute("""
local M,E=RogueSimProfiles,RogueSimEngine
local F=RogueSimClasses.active.combat.fight
local hit,at=F.hit,F.at
local last,placed,armed,tick
F.hit=function(self,name,...)
 if name=="Auto Shot" then last=self.t end
 if name=="Immolation Trap" and not tick then tick=self.t end
 return hit(self,name,...)
end
F.at=function(self,name,t,...)
 if name=="armImmolation" then placed,armed=self.t,t end
 return at(self,name,t,...)
end
local profiles={}
for i,b in ipairs(RogueSimClasses.active.builds) do
 if b.tier=="pre" then profiles[b.style]=i end
end
local function run(style,duration)
 local p=M.build(M.preset(profiles[style],true,"Human"),{duration=duration,durationVariation=0})
 return E.Run(p,1,123).abilities["Auto Shot"]
end
run("mm",20)
local launch=last
local before=run("mm",launch+25/40-.001)
assert(last<launch)
local after=run("mm",launch+25/40+.001)
assert(last==launch and before.casts==after.casts)
run("sv_weave",20)
assert(armed-placed>=.8 and armed-placed<=1.6 and math.abs(tick-armed-3)<1e-6)
""")

def main():
    impact_boundaries()
    vm=modules.load("HUNTER");g=vm.globals()
    vm.execute(HOOK)
    # 1 to 3. Eight targets.
    p,eight=fights(vm,g,8,60)
    second=0
    gaps=[]
    for fight in eight:
        volleys=spent(fight,VOLLEY)
        assert volleys and volleys[0]==0,"the fight opens with Volley"
        first=min(t for kind,t,a in fight if kind=="spend" and t>0)
        assert first>5,("nothing is cast under the opening channel",first)
        assert not [t for t in spent(fight,STING) if t<first],"no Serpent Sting under the channel"
        shots=[t for kind,t,a in fight if kind=="shot" and t>=first]
        assert len(shots)>=3,shots
        gaps.append(shots[1]-shots[0])
        assert len(volleys)<=2,volleys
        if len(volleys)==2:
            second+=1
            traps=spent(fight,TRAP)
            assert len(traps)>=2 and 0<volleys[1]-traps[1]<2.1,("second Volley right after the second trap",volleys,traps)
            assert 27<volleys[1]<35,volleys
    assert statistics.median(gaps)<1.6,("Auto Shots of the walk in are timed with Rapid Fire",statistics.median(gaps))
    share=second/len(eight)
    assert .35<=share<=.75,("share of fights with a second Volley",share)
    # 4. The sortie.
    _,two=fights(vm,g,2,60)
    stings=statistics.mean(len(spent(fight,STING)) for fight in two)
    assert 2.9<=stings<=3.1,("Serpent Stings a fight at two targets",stings)
    _,one=fights(vm,g,1,60)
    single=statistics.mean(len(spent(fight,STING)) for fight in one)
    assert 1.9<=single<=2.1,("Serpent Stings a fight at one target",single)
    # The six reference cases, at the working tolerance of the task.
    refs={x["Targets"]:x for x in json.loads(Path("tests/multi_refs.json").read_text(encoding="utf-8")) if x["Name"]=="sv_melee"}
    M,E=g.RogueSimProfiles,g.RogueSimEngine
    presets={(b.style,b.tier):i for i,b in g.RogueSimClasses.active.builds.items()}
    errors={}
    for targets,x in sorted(refs.items()):
        b=M.preset(presets["sv_melee","pre"],True,"Human")
        target=dict(M.copy(M.target).items())
        if targets>1:target["count"]=targets
        q=M.build(b,vm.table_from(dict(duration=x["Duration"],durationVariation=0,target=vm.table_from(target))))
        r=E.Run(q,400,12345)
        errors[targets]=100*(r.dps/x["DPS"]-1)
        if targets>=5:
            volley=r.abilities["Volley"].dps
            wanted=x["Actions"]["1279715"][1]
            assert abs(volley/wanted-1)<.12,("Volley DPS against the reference",targets,volley,wanted)
    assert all(abs(e)<2 for e in errors.values()),errors
    print("second Volley in %.0f %% of fights at eight targets, %.2f s between the first Auto Shots of the walk in"%(100*share,statistics.median(gaps)))
    print("Serpent Stings a fight: %.2f at two targets, %.2f at one"%(stings,single))
    print("gap to WoWSims at 400 fights: "+", ".join("x%d %+.2f %%"%(k,v) for k,v in errors.items()))
    print("Melee Hunter opening Volley, walk in, second Volley and sortie OK")

if __name__=="__main__":
    main()
