"""Hunter pets, checked against rules read in WoWSims Forever.

    python tests/hunter_pets.py

Read-only: it replays Lua fights and compares them with tests/pet_refs.json (500 reference fights a
family). What it pins down, with the place in the reference each rule comes from (revision in
DeltaSim/Catalog.lua):

1. Lava Breath deals its level 60 points, 122 to 137 before multipliers: 106 base points and 0.442 a
   level up to the rank's last level, 54 (spell 444681).
2. Tamed Pet Passive raises physical damage alone (school mask 1), so a breath or a poison goes without
   the family's bonus: the Wind Serpent's Lightning Breath has no +7%.
3. The Core Hound has no Dash or Dive. It runs in with Bestial Swiftness (+30%), attacks at 0.67 s and
   casts at its first look in reach. The other families open with a sprint whose global cooldown holds
   the first skill back, and the Boar charges: first attack at 0.22 s with 490 attack power more
   (hunter/pets.go).
4. A change of attack speed stretches or shortens the running swing (core/attack.go, rescaleSwing). A
   crit that starts Frenzy is followed 1.54 s later and not 2 s, and a swing Frenzy runs out under
   takes longer than 1.54 s.
5. Scorpid Poison rolls to land as a melee special, its ticks roll the pet's melee crit and double, and
   the tick that falls with the poison's end deals nothing; Web's ticks crit the same way
   (hunter/pets.go, spelldata/spell.go).
6. Blackhand's Breadth marks the target for its wearer's own hits: the pet's crit chance is the same
   under the mark and after it (forever/items_trinkets.go).
7. Seven families have a technique that they use against several enemies alone (MaxTargets, spellConfig): the
   Raptor's Savage Rend, the Hyena's Tendon Rip, the Bear's Swipe on three of them, the Gorilla's
   Thunderstomp on four, Pinch, Dismember and Mine! on one. Lava Breath reaches a second enemy (targetsOf).
   Thunderstomp strikes one enemy alone in the reference: it reads the area in the wrong column of the row.
8. A Dragonbreath Chili breathes once in ten seconds at most, on every enemy in front
   (forever/consumables_dragonbreath_chili.go), for the Hunter and the Paladin as for the others.
9. Every pet strikes each two seconds, a cat too unless it was tamed faster (hunter/pets.go, petAttackSpeeds). It
   takes the melee haste of its owner at the next beat, one every 5.25 s (core/pet.go, PetUpdateInterval): the
   fifteen seconds of Rapid Fire quicken it from one beat to another, two or three beats long. A rating of haste
   goes to it whole (hunter/pets.go, makeStatInheritance). The pace of his own cat is read
   from the client out of combat, beside what quickens him, and goes to wowsims.com with the rest.
"""
import json,statistics,sys
from pathlib import Path
import modules

HOOK=r"""
LOG={}
local class=DeltaSimClasses.active
-- What the pet's functions remember: the fight keeps its state in their outer variables.
local function peek(play,name)
 for i=1,99 do
  local key,value=debug.getupvalue(play,i)
  if not key then return end
  if key==name then return value end
 end
end
local swing,poison
DeltaSimEngine.trace={
 at=function(t,key,when,play)
  if key=="pet" then swing=play end
  if key=="Scorpid Poison" then poison=peek(play,"d") end
 end,
 landed=function(t,name,mode,dealt,critical)
  if mode~="pet" and mode~="petSkill" and mode~="petSpell" and mode~="petTick" or name=="Hawk" then return end
  -- Points before the multipliers of the family and of Bestial Wrath.
  local family=peek(swing,"family")
  local magic=family/(1+class.families[PET].bonus/100)
  local scale=mode=="pet" and family*.83 or mode=="petSkill" and family or magic
  local pulse=poison and poison.play
  LOG[#LOG+1]=string.format("%s|%.4f|%.4f|%.3f|%d|%.4f|%.4f",name,t,AMOUNT/scale/(peek(swing,"wrath")>t and 1.5 or 1),dealt,critical and 1 or 0,
   pulse and peek(pulse,"poisonStacks") or 0,(pulse and peek(pulse,"poisonEnd") or 0)-t)
 end,
 attack=function(t,name,mode,amount) AMOUNT=amount end,
}
"""

def fights(vm,g,pet,count):
    """One list of (name, time, points before multipliers, damage, crit, poison stacks, poison left) a fight."""
    M,E=g.DeltaSimProfiles,g.DeltaSimEngine
    g.PET=pet
    b=M.preset(3,True,"Human");b.options.pet=pet
    p=M.build(b,vm.table_from(dict(duration=180,durationVariation=0)))
    assert not p.error,p.error
    out=[]
    for seed in range(1,count+1):
        vm.execute("LOG={}")
        E.Run(p,1,seed)
        rows=[line.split("|") for line in g.LOG.values()]
        out.append([(n,float(t),float(a),float(d),c=="1",float(s),float(e)) for n,t,a,d,c,s,e in rows if n!="Hawk"])
    return out

def named(fight,name):
    return [x for x in fight if x[0]==name]

def main():
    vm=modules.load("HUNTER");g=vm.globals()
    vm.execute(HOOK)
    module=g.DeltaSimClasses.active
    assert module.builds[3].style=="bm"
    # 1 and 3. Core Hound.
    hound=fights(vm,g,"CoreHound",40)
    breaths=[x[2] for f in hound for x in named(f,"Lava Breath")]
    assert 122.8<min(breaths) and max(breaths)<136.9 and abs(statistics.mean(breaths)-129.87)<.6,("Lava Breath points",min(breaths),max(breaths))
    for f in hound:
        assert abs(named(f,"Pet Attack")[0][1]-7/(8*1.3))<.001,("Core Hound's first attack",named(f,"Pet Attack")[0][1])
        skill=min(x[1] for x in f if x[0]!="Pet Attack")
        assert 7/(8*1.3)<=skill<7/(8*1.3)+.35,("Core Hound's first skill at its first look in reach",skill)
    # 3. A sprint's global cooldown holds the first skill back; the Boar charges.
    bat=fights(vm,g,"Bat",60)
    for f in bat:
        assert abs(named(f,"Pet Attack")[0][1]-7/(8*1.8))<.001
        assert 1.5<=named(f,"Bite")[0][1]<7/(8*1.8)+.35+1.6,named(f,"Bite")[0][1]
    boar=fights(vm,g,"Boar",60)
    for f in boar:
        assert abs(named(f,"Pet Attack")[0][1]-7/(8*3.9))<.001
    first=statistics.mean(named(f,"Pet Attack")[0][2] for f in boar)
    later=statistics.mean(x[2] for f in boar for x in named(f,"Pet Attack")[1:])
    assert abs(first-later-70)<8,("Charge's 490 attack power on the first swing",first,later)
    # 2. No family bonus on a breath.
    serpent=fights(vm,g,"WindSerpent",20)
    points=[x[2] for f in serpent for x in named(f,"Lightning Breath")]
    assert 86<=min(points) and max(points)<=98,(min(points),max(points))
    assert module.families.WindSerpent.bonus==7
    # 4. The running swing follows the attack speed.
    after_crit=[];stretched=0;slow=0;total=0
    for f in bat:
        attacks=named(f,"Pet Attack")
        frenzy=-1
        for a,b in zip(attacks,attacks[1:]):
            gap=b[1]-a[1];total+=1
            calm=not 3<a[1]<27  # Rapid Fire runs from 5 to 20 s, and the pet keeps its haste until the next beat.
            if a[4] and calm and frenzy<=a[1]:after_crit.append(gap)
            if a[4]:frenzy=a[1]+8
            if calm and 1.56<gap<1.99:stretched+=1
            if calm and gap>1.99:slow+=1
    assert after_crit and max(after_crit)<1.55,("the attack after a crit that starts Frenzy",max(after_crit))
    assert stretched/total>.02,("swings stretched when Frenzy runs out or shortened by a Bite's crit",stretched/total)
    assert slow/total<.10,("share of 2 s swings",slow/total)
    count=statistics.mean(len(named(f,"Pet Attack")) for f in bat)
    assert abs(count-117.1)<.6,("the Bat's attacks a fight, 117.1 in the reference",count)
    # 5. Scorpid Poison and Web.
    scorpid=fights(vm,g,"Scorpid",40)
    ticks=[x for f in scorpid for x in named(f,"Scorpid Poison")]
    crits=sum(x[4] for x in ticks)/len(ticks)
    assert .26<crits<.35,("Scorpid Poison ticks roll the pet's melee crit",crits)
    assert all(x[3]>0 and 1<=x[5]<=5 for x in ticks)
    assert all(abs(x[2]-5*x[5])<1e-6 for x in ticks),"five points a stack"
    # Two seconds apart for ten seconds: the fifth tick falls with the poison's end and deals nothing.
    assert min(x[6] for x in ticks)>1.99,("no tick at the poison's end",min(x[6] for x in ticks))
    spider=fights(vm,g,"Spider",40)
    web=[x for f in spider for x in named(f,"Web")]
    assert .24<sum(x[4] for x in web)/len(web)<.37,"Web ticks roll the pet's melee crit"
    assert all(abs(x[2]-13)<1e-6 for x in web)
    # 6. The mark is the wearer's.
    inside=[x[4] for f in bat for x in named(f,"Pet Attack") if 5<x[1]<25 and x[3]>0]
    outside=[x[4] for f in bat for x in named(f,"Pet Attack") if x[1]>25 and x[3]>0]
    gap=statistics.mean(inside)-statistics.mean(outside)
    assert abs(gap)<.035,("the pet's crit share under Blackhand's Breadth and after it",gap)
    M,E=g.DeltaSimProfiles,g.DeltaSimEngine
    vm.execute("DeltaSimEngine.trace=nil")
    # 7. What a family does against several enemies. The figures are those of the reference, 500 fights against three enemies.
    melee=next(i for i,x in module.builds.items() if x.style=="sv_melee")
    def crowd(pet,count,fights=300,chili=False):
        b=M.preset(melee if chili else 1,True,"Orc");b.options.pet=pet
        if chili:b.consumes[12217]=True
        target=dict(level=63,armor=3731,sunder=True,curseOfElements=True,curseOfRecklessness=True,giftOfArthas=True)
        if count>1:target["count"]=count
        r=E.Run(M.build(b,vm.table_from(dict(duration=180,durationVariation=0,target=vm.table_from(target)))),fights,7)
        return {k:(v.casts/1,v.hits+v.crits,v.ticks,v.dps) for k,v in r.abilities.items()}
    several={"Raptor":("Savage Rend",1.0,1.46),"Bear":("Swipe",24.8,13.17),"Crab":("Pinch",1.1,.66),"Crocilisk":("Dismember",12.0,4.99),"Hyena":("Tendon Rip",6.0,2.99),"BirdOfPrey":("Mine!",2.0,.71),
     "Gorilla":("Thunderstomp",3.0,None)}
    for pet,(name,casts,dps) in several.items():
        assert name not in crowd(pet,1,20) or crowd(pet,1,20)[name][0]==0,(pet,"no",name,"on one enemy")
        got=crowd(pet,3)[name]
        assert abs(got[0]-casts)<.12*max(1,casts) and (dps is None or abs(got[3]-dps)<.05+.04*dps),(pet,name,got,casts,dps)
    swipe,breath,stomp=crowd("Bear",3)["Swipe"],crowd("CoreHound",3)["Lava Breath"],crowd("Gorilla",5)["Thunderstomp"]
    assert 2.7<swipe[1]/swipe[0]<=3 and 1.9<breath[1]/breath[0]<=2 and 3.2<stomp[1]/stomp[0]<=4,(swipe,breath,stomp)
    # 8. The chili: an interval between two breaths, and one strike for each enemy.
    alone,among=(crowd("Raptor",n,300,True)["Dragonbreath Chili"] for n in (1,3))
    assert 6.5<alone[0]<11 and abs(among[0]/alone[0]-1)<.05 and .78<alone[1]/alone[0]<.96 and 2.9<among[1]/alone[1]<3.1,(alone,among)
    # 9. The moments when the running swing changes its pace, from the time of the blows around them.
    vm.execute(HOOK)
    lasts=[];starts=[]
    for speed in (None,1.25):
        b=M.preset(1,False,"Human");b.options.pet="Cat";b.options.petSpeed=speed
        p=M.build(b,vm.table_from(dict(duration=60,durationVariation=0)));calm=2/(speed or 1)
        for seed in range(1,41):
            vm.execute("LOG={}");E.Run(p,1,seed)
            blows=[float(l.split("|")[1]) for l in g.LOG.values() if l.startswith("Pet Attack|")];gaps=[b-a for a,b in zip(blows,blows[1:])]
            quick=[i for i,x in enumerate(gaps) if x<calm-1e-3]
            assert all(abs(x-calm)<2e-4 for i,x in enumerate(gaps) if not quick[0]<=i<=quick[-1]),(speed,gaps)
            on=(1.4*blows[quick[0]+1]-blows[quick[0]]-calm)/.4;off=(calm+1.4*blows[quick[-1]]-blows[quick[-1]+1])/.4
            starts.append(on);lasts.append(round((off-on)/5.25,2))
    # The Shard of the Defiler, 150 of haste rating; then an elixir that only helps his blows against a demon, of which it takes a tenth.
    b=M.preset(melee,False,"Human");b.options.pet="Boar";b.gear[16]=17142
    p=M.build(b,vm.table_from(dict(duration=60,durationVariation=0)));quick=p.hasteMult/1.15
    vm.execute("LOG={}");E.Run(p,1,3)
    blows=[float(l.split("|")[1]) for l in g.LOG.values() if l.startswith("Pet Attack|")]
    assert any(abs(y-x-2/1.15/quick)<2e-4 for x,y in zip(blows,blows[1:])),(quick,blows)
    b=M.preset(1,False,"Human");b.consumes[9224]=True
    assert M.build(b,vm.table_from(dict(target=vm.table_from(dict(mob=2))))).slays==180 and M.build(b).slays is None
    assert set(lasts)=={2.,3.} and lasts.count(3.)>.7*len(lasts),lasts # 15 s are 2.86 beats
    assert min(starts)>5 and max(starts)<7+5.25 and max(starts)-min(starts)>4,(min(starts),max(starts))
    vm.execute("DeltaSimEngine.trace=nil")
    print(vm.execute("""
    local M,L=DeltaSimProfiles,{family="Cat",pet=2,mine=nil,busy=false}
    UnitCreatureFamily=function(unit) return unit=="pet" and L.family or nil end
    local sheet=M.live(DeltaSimDB);local weapon=DeltaSimCatalog.items[sheet.gear[16] or 0]
    local base=weapon and weapon.speed or 2
    UnitAttackSpeed=function(unit) if unit=="pet" then return L.pet end return L.mine or base end
    InCombatLockdown=function() return L.busy end
    local function told() return M.live(DeltaSimDB).options.petSpeed end
    local seen=0
    for rate,name in pairs({[.74]="SlowerAttackIII",[.8]="SlowerAttackII",[1.17]="FasterAttackI",[1.25]="FasterAttackII",[1.33]="FasterAttackIII",[1.43]="FasterAttackIV",[1.54]="FasterAttackV",[1.67]="FasterAttackVI",[2]="FasterAttackVII"}) do
     -- Alone, then under a haste of 15 % that its owner has too.
     for _,quick in ipairs({1,1.15}) do L.pet,L.mine=2/rate/quick,base/quick;assert(told()==rate,rate) end
     local b=M.preset(3,false,"Human");b.options.petSpeed=rate
     assert(DeltaSim.exchange.fight(b,{target=M.target}):find('"petAttackSpeed":"'..name..'"',1,true),name);seen=seen+1
    end
    L.mine=nil
    for _,pet in ipairs({2,1.1}) do L.pet=pet;assert(told()==nil,pet) end -- none, and a speed that no cat has
    L.pet=1.6;L.busy=true;assert(told()==nil);L.busy=false
    L.family="Boar";assert(told()==nil);L.family="Cat";assert(told()==1.25)
    issecretvalue=function(v) return v==L.pet end;assert(told()==nil);issecretvalue=nil
    UnitAttackSpeed=function() error("no pet") end;assert(told()==nil);UnitAttackSpeed=nil;assert(told()==nil)
    assert(not DeltaSim.exchange.fight(M.preset(3,false,"Human"),{target=M.target}):find("petAttackSpeed",1,true))
    return "The pace of his cat: "..seen.." of them read beside his own haste, and named for wowsims.com"
    """))
    print("Rapid Fire quickens the pet from beat to beat: %d times two of them, %d times three"%(lasts.count(2.),lasts.count(3.)))
    print("Against several enemies: %s; Swipe %.1f enemies, Lava Breath %.1f, Thunderstomp %.1f"%(", ".join("%s %.1f"%(v[0],crowd(k,3,100)[v[0]][3]) for k,v in several.items()),swipe[1]/swipe[0],breath[1]/breath[0],stomp[1]/stomp[0]))
    # The 19 families against the reference, at the working tolerance of the task.
    names={"Pet Attack"}|{a.name for a in module.petSkills.values()}
    rows={}
    for x in json.loads(Path("tests/pet_refs.json").read_text(encoding="utf-8")):
        b=M.preset(3,True,"Human");b.options.pet=x["Pet"]
        r=E.Run(M.build(b,vm.table_from(dict(duration=180,durationVariation=0))),300,12345)
        native=sum(v[1] for k,v in x["Actions"].items() if "/" in k and not k.startswith("Hawk "))
        lua=sum(v.dps for k,v in r.abilities.items() if k in names)
        rows[x["Pet"]]=(100*(r.dps/x["DPS"]-1),100*(lua/native-1))
        for key,name,limit in (("444681","Lava Breath",3),("25012","Lightning Breath",3),("24587","Scorpid Poison",7),("1265883","Web",6)):
            wanted=[v[1] for k,v in x["Actions"].items() if k.endswith("/"+key)]
            if wanted:
                assert abs(100*(r.abilities[name].dps/wanted[0]-1))<limit,(x["Pet"],name,r.abilities[name].dps,wanted[0])
    assert all(abs(total)<1.2 and abs(pet)<2.5 for total,pet in rows.values()),rows
    worst=max(rows,key=lambda k:abs(rows[k][1]))
    print("Lava Breath %.1f points on average, Core Hound's first skill at %.2f s"%(statistics.mean(breaths),statistics.mean(min(x[1] for x in f if x[0]!="Pet Attack") for f in hound)))
    print("Bat: %.1f attacks a fight, %.1f %% of 2 s swings, %.1f %% stretched or shortened"%(count,100*slow/total,100*stretched/total))
    print("Scorpid Poison: %.0f %% of ticks crit; pet crit under the mark %+.1f points"%(100*crits,100*gap))
    print("19 families at 300 fights: total within %.2f %%, pet part within %.2f %% (%s)"%(max(abs(v[0]) for v in rows.values()),abs(rows[worst][1]),worst))
    print("hunter pets: pass")

if __name__=="__main__":
    main()
