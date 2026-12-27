"""Melee Survival Hunter against several targets, checked against rules read in WoWSims Forever.

    python tests/hunter_melee.py

Read-only: it replays Lua fights and compares them with tests/multi_refs.json. What it pins down, with
the place in the reference each rule comes from (revision in DeltaSim/Catalog.lua):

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
5. Every extra attack rolls Quick Strikes, the strike of Windfury Totem too (hunter/aspects.go, EV-0136): without it the
   usual fight is 0.6 % short.
6. Strider Kick has the cooldown that Aimed Shot and Multi-Shot share, category 2 of the game's file: eight seconds after a
   kick, six after a shot. Real fights below level 60 say so too, 71 times out of 71 (docs/AVANT-60.md).
7. On the way in, Multi-Shot follows the sting and the Arcane Shot when he stands: 0.5 s without a step (melee.apl).
8. Barrage is worth 5 % a point to Aimed Shot, Multi-Shot and Volley (spell 19461, class mask 143360).
9. Savage Strikes serves Strider Kick and Wing Clip as much as Raptor Strike and Mongoose Bite (spell 19159, class mask 66, 2097152). In
   real fights below level 60 too: 19.1 % of 1,033 blows of the first two are critical, 17.6 % of 948 of the others.
10. What a set gives to blows it gives to shots: the 50 of attack power of Dal'Rend's Arms.
11. Hunter's Mark, cast 22 s before the pull, runs out at 98 s. Who has no mana for another one bites no more: Expose Prey asks for it
   (talents_survival.go, registerExposePrey).
12. Efficiency lowers what a melee technique costs as much as a shot, 3 % a point, and leaves the traps and the mark alone (spell 19416).
"""
import json,statistics,sys
from pathlib import Path
import modules

HOOK=r"""
LOG={}
DeltaSimEngine.trace={
 spend=function(t,mana) LOG[#LOG+1]=string.format("spend %.3f %.0f",t,mana) end,
 attack=function(t,name) if name=="Auto Shot" then LOG[#LOG+1]=string.format("shot %.3f 0",t) end end,
}
"""
VOLLEY,TRAP,STING,ARCANE=490,520,230,189

def fights(vm,g,targets,count):
    M,E=g.DeltaSimProfiles,g.DeltaSimEngine
    presets={(b.style,b.tier):i for i,b in g.DeltaSimClasses.active.builds.items()}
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
local M,E=DeltaSimProfiles,DeltaSimEngine
local last,placed,armed,tick
E.trace={
 attack=function(t,name)
  if name=="Auto Shot" then last=t end
  if name=="Immolation Trap" and not tick then tick=t end
 end,
 at=function(t,key,when) if key=="armImmolation" then placed,armed=t,when end end,
}
local profiles={}
for i,b in ipairs(DeltaSimClasses.active.builds) do
 if b.tier=="pre" then profiles[b.style]=i end
end
local function run(style,duration)
 local p=M.build(M.preset(profiles[style],true,"Human"),{duration=duration,durationVariation=0})
 return E.Run(p,1,123).abilities["Auto Shot"]
end
run("mm",20)
local launch=last
local before=run("mm",launch+12/40-.001)
assert(last<launch)
local after=run("mm",launch+12/40+.001)
assert(last==launch and before.casts==after.casts)
run("sv_weave",20)
assert(armed-placed>=.8 and armed-placed<=1.6 and math.abs(tick-armed-3)<1e-6)
""")

def talents():
    """Rules 6 to 8: what each technique does and when, for builds that nobody publishes."""
    vm=modules.load("HUNTER")
    print(vm.execute("""
local M,E,C=DeltaSimProfiles,DeltaSimEngine,DeltaSimCharacter
local log
E.trace={attack=function(t,name,_,amount) log[#log+1]={t,name,amount} end}
local presets={}
for i,b in ipairs(DeltaSimClasses.active.builds) do if b.tier=="pre" then presets[b.style]=i end end
local function play(style,code,fights,duration)
 local b=M.preset(presets[style],true,"Human");b.talents=C.ParseTalentString(code);assert(M.validTalents(b.talents)==true,code)
 local p,out=M.build(b,{duration=duration,durationVariation=0,rates={},target=M.copy(M.target)}),{};assert(not p.error,p.error)
 for seed=1,fights do log={};E.Run(p,1,seed);out[seed]=log end
 return out
end
-- 6. A hybrid with the kick, and who strikes.
local least,seen={kick=99,shot=99},0
for _,q in ipairs({{"sv_weave","-00530501114-5002302300502201 51"},{"sv_melee","53200005001-005005-5002302300500221"}}) do
 for _,fight in ipairs(play(q[1],(q[2]:gsub(" ","")),20,180)) do
  local kick,shot
  for _,a in ipairs(fight) do
   if a[2]=="Strider Kick" then if shot then least.shot=math.min(least.shot,a[1]-shot);seen=seen+1 end;kick=a[1]
   elseif a[2]=="Aimed Shot" or a[2]=="Multi-Shot" then if kick then least.kick=math.min(least.kick,a[1]-kick);seen=seen+1 end;shot=a[1] end
  end
 end
end
assert(seen>300 and least.shot>5.999 and least.shot<6.3 and least.kick>8 and least.kick<9.6,seen.." "..least.shot.." "..least.kick)
-- 7. The walk in.
local volleys,late=0,0
for _,fight in ipairs(play("sv_melee","53200005001-005005-5002302300500221",60,12)) do
 for _,a in ipairs(fight) do if a[2]=="Multi-Shot" then volleys=volleys+1;assert(a[1]>3.3,a[1]) end end
end
assert(volleys>0 and volleys<=60,volleys)
-- 8. The same shot, with Barrage and without it.
local with,without=play("mm","502-0053552201523051-5",20,60),play("mm","502-0053552201520051-5",20,60)
local n=0
for seed=1,20 do
 local a,b={},{}
 for _,x in ipairs(with[seed]) do if x[2]=="Aimed Shot" then a[#a+1]=x[3] end end
 for _,x in ipairs(without[seed]) do if x[2]=="Aimed Shot" then b[#b+1]=x[3] end end
 if a[1] and b[1] then assert(math.abs(a[1]/b[1]-1.15)<1e-9,a[1]/b[1]);n=n+1 end
end
assert(n>=15,n)
E.trace=nil
-- 9. The same fights with the talent and without it.
local function critical(points)
 local hits,crits={},{}
 E.trace={landed=function(t,name,_,dealt,critical) if dealt and dealt>0 then hits[name]=(hits[name] or 0)+1;if critical then crits[name]=(crits[name] or 0)+1 end end end}
 local b=M.preset(presets.sv_melee,true,"Human");b.talents=C.ParseTalentString("53200005001-005005-5002302300500221")
 local p=M.build(b,{duration=180,durationVariation=0,rates={},target=M.copy(M.target)});assert(not p.error,p.error)
 p.talents.savageStrikes=points
 E.Run(p,120,7);E.trace=nil
 for name,n in pairs(hits) do hits[name]=100*(crits[name] or 0)/n end
 return hits
end
local strong,plain=critical(2),critical(nil)
for name,most in pairs({["Raptor Strike"]=2.6,["Mongoose Bite"]=3,["Strider Kick"]=2.6,["Wing Clip"]=1.4}) do
 assert(math.abs(strong[name]-plain[name]-4)<most,name.." "..strong[name].." "..plain[name])
end
-- 10. The sheet with the two swords, and with one of them alone.
local function wearing(...)
 local b=M.preset(presets.mm,true,"Human")
 for slot=1,17 do b.gear[slot],b.ench[slot],b.suffix[slot]=nil,nil,nil end
 for j=1,select("#",...),2 do b.gear[select(j,...)]=select(j+1,...) end
 local p=M.build(b,{duration=60,durationVariation=0,rates={},target=M.copy(M.target)});assert(not p.error,p.error);return p
end
local pair,left,right,none=wearing(16,12940,17,12939),wearing(16,12940),wearing(17,12939),wearing()
assert(pair.ap-left.ap-right.ap+none.ap==50 and pair.rap-left.rap-right.rap+none.rap==50,"Dal'Rend's Arms")
-- 11. A purse that Wing Clip empties, 32 of mana at a time with Resourcefulness, before there is enough for the mark.
local late,early,marks=0,0,0
do
 local b=M.preset(presets.sv_melee,true,"Human");b.talents=C.ParseTalentString("53200015--500230230250222151")
 local p=M.build(b,{duration=180,durationVariation=0,rates={},target=M.copy(M.target)});assert(not p.error,p.error)
 p.mana,p.mp5,p.spirit=1200,0,20
 E.trace={attack=function(t,name) if name=="Mongoose Bite" then if t>110 then late=late+1 else early=early+1 end end end,
  spend=function(t,mana) if mana==60 then marks=marks+1 end end}
 E.Run(p,40,3);E.trace=nil
end
assert(marks==0 and late==0 and early>120,marks.." "..late.." "..early)
-- 12. What each technique takes at its first use, with the talent and without it.
local function prices(points)
 local b=M.preset(presets.sv_melee,true,"Human");b.talents.efficiency,b.loose=points,true
 local p=M.build(b,{duration=60,durationVariation=0,rates={},target=M.copy(M.target)});assert(not p.error,p.error)
 local out,last,at={}
 E.trace={spend=function(t,mana) last,at=mana,t;out[mana]=true end,attack=function(t,name) if t==at then out[name]=out[name] or last end end}
 E.Run(p,1,3);E.trace=nil
 return out
end
local whole,less=prices(nil),prices(5)
for _,name in ipairs({"Mongoose Bite","Raptor Strike","Wing Clip","Strider Kick","Arcane Shot"}) do
 assert(whole[name] and less[name] and math.abs(less[name]/whole[name]-.85)<1e-9,name.." "..tostring(whole[name]).." "..tostring(less[name]))
end
assert(whole[245] and less[245],"an Immolation Trap")
return string.format("Kick and shots, %d in a row: %.2f s at least after a shot, %.2f after a kick; Multi-Shot in %d walks in of 60; Barrage on an Aimed Shot x1.15",seen,least.shot,least.kick,volleys)
"""))

def main():
    impact_boundaries()
    talents()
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
    M,E=g.DeltaSimProfiles,g.DeltaSimEngine
    presets={(b.style,b.tier):i for i,b in g.DeltaSimClasses.active.builds.items()}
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
    assert all(abs(e)<2 for e in errors.values()) and abs(errors[1])<.6,errors
    print("second Volley in %.0f %% of fights at eight targets, %.2f s between the first Auto Shots of the walk in"%(100*share,statistics.median(gaps)))
    print("Serpent Stings a fight: %.2f at two targets, %.2f at one"%(stings,single))
    print("gap to WoWSims at 400 fights: "+", ".join("x%d %+.2f %%"%(k,v) for k,v in errors.items()))
    print("Melee Hunter opening Volley, walk in, second Volley and sortie OK")

if __name__=="__main__":
    main()
