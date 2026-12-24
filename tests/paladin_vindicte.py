"""Retribution Paladin, Unsealed Wrath in its phase 1 set, checked against rules read in WoWSims Forever.

    python tests/paladin_vindicte.py

Read-only: it replays Lua fights and compares them with tests/combat_refs.json. What it pins down, with
the place in the reference each rule comes from (revision in DeltaSim/Catalog.lua):

1. A spell deals its level 60 points. Three tooltips state those of the rank's last level, 65: Judgement
   of Command is half of 339 to 373, Judgement of Righteousness 170 to 187, Holy Strike adds 81 to 105
   before its weapon percent (spells 20966, 20286, 10333).
2. Judgement of Command is a melee special with no active defense: it rolls to hit and to crit on the
   melee table and is never dodged (paladin/seal_of_command.go). The pre-raid set has no expertise, so
   its swings are dodged and the judgement is not.
3. A rotation with nothing it can pay for looks again after a reaction time drawn between 150 and 350 ms
   (core/gcd.go), not on a fixed 250 ms grid. With the five pieces that judge every 7.5 s, the outfit of
   the page until 23 December 2026, the grid put a seal's 30 s end at the very instant a Judgement came up
   and that Judgement was lost.
4. Hammer of Wrath starts a global cooldown of 1 s (spell 24239) and, as a ranged hit, goes without
   Conviction's crit like Judgement of Righteousness (paladin/talents_retribution.go, EV-0249). With
   1.5 s after each of its two casts, a 45 s fight lost its fifth Holy Strike.
5. Divine Precision helps the spells that its class mask names (1310904): Holy Strike lands like Consecration and Holy
   Shock, the seals and the judgements get nothing. The published builds are at the hit cap and hid it.
6. Smite Demon, of the Demonslaying enchant, strikes demons alone (spell 13907, TargetCreatureType).
7. A piece that gives mana serves in every fight of a series.
8. Serpentbane Crown is a cast of a second and a half, less with haste. It goes at his first look, before anything else,
   and nothing goes before its end, but the swings leave at their pace (core/attack.go, EV-0334).
9. A pulse of the Oil of Immolation is a spell of its own: a critical one feeds Vengeance, that of a Consecration does not
   (paladin/talents_retribution.go).
10. Consecrated Ground is a mark on the enemy: it raises the whole of a Holy blow, the share of Judgement of the Crusader too
   (paladin/consecration.go).
11. Out of mana, he goes on looking at his list, and a look queues the Holy Strike that comes back within four tenths of a second. It
   leaves by itself: a Judgement that the mana allows only since then comes after it (core/spell_queueing.go).
"""
import json,statistics,sys
from pathlib import Path
import modules

HOOK=r"""
LOG={}
DeltaSimEngine.trace={
 spend=function(t,mana) LOG[#LOG+1]=string.format("spend|%.6f|%.3f|0|0",t,mana) end,
 attack=function(t,name,mode,amount,f,own)
  if name~="Judgement of Command" and name~="Judgement of Righteousness" and name~="Holy Strike" then return end
  -- Without Judgement of the Crusader's share, which holy() adds at the full coefficient. Every landed swing
  -- renews its 40 s.
  LOG[#LOG+1]=string.format("%s|%.6f|%.6f|%.4f|%.4f",name,t,amount-.429*JOTC/own.scale("Holy")(t),f.sp,f.ap)
 end,
}
"""
JUDGEMENT=81.9  # 91 mana with Benediction 5/5.

# The outfit of the page until then: five pieces of the set 2106, and what went with them.
FAST={2:278475,3:280929,5:280928,6:278308,7:280927,8:280926,9:280211,10:280925,11:278311,12:278921,13:22321,14:270275,16:278217}

def case(g,vm,gear,pieces={}):
    M=g.DeltaSimProfiles
    presets={(b.style,b.tier):i for i,b in g.DeltaSimClasses.active.builds.items()}
    b=M.preset(presets["unsealed_wrath",gear],True,"Human")
    for slot,i in pieces.items():b.gear[slot]=i
    p=M.build(b,vm.table_from(dict(duration=180,durationVariation=0)))
    assert not p.error,p.error
    return p

def fights(vm,g,p,count):
    out=[]
    for seed in range(1,count+1):
        vm.execute("LOG={}")
        g.JOTC=161+(33 if p.equipment[18]==23203 else 0)
        g.DeltaSimEngine.Run(p,1,seed)
        out.append([(x[0],float(x[1]),float(x[2]),float(x[3]),float(x[4])) for x in (line.split("|") for line in g.LOG.values())])
    return out

def main():
    vm=modules.load("PALADIN");g=vm.globals()
    vm.execute(HOOK)
    pre,bis,fast=case(g,vm,"pre"),case(g,vm,"bis"),case(g,vm,"bis",FAST)
    assert pre.talents.improvedSeals==5 and pre.talents.sacredArbiter==1 and pre.talents.benediction==5
    assert (fast.sets[2106] or 0)>=5,"these pieces judge every 7.5 s"
    improved=1.15
    report=[]
    for label,p in (("pre-raid",pre),("phase 1",bis),("a Judgement every 7.5 s",fast)):
        log=fights(vm,g,p,60)
        rows=[x for f in log for x in f]
        # 1. Level 60 points.
        for name,low,high in (("Judgement of Command",169.5,186.5),("Judgement of Righteousness",170,187)):
            rolls=[x[2]/improved-.429*x[3] for x in rows if x[0]==name]
            assert rolls and low-.01<min(rolls) and max(rolls)<high+.01,(label,name,min(rolls),max(rolls))
        # Holy Strike: half of (normalized weapon damage + flat points + spell power share), then Sacred Arbiter.
        w=p.mh
        flat=[x[2]/(.5*1.2)-.429*x[3]-x[4]*3.3/14-(w.min+w.max)/2 for x in rows if x[0]=="Holy Strike"]
        assert abs(statistics.mean(flat)-93)<3,(label,"Holy Strike's flat points, 81 to 105",statistics.mean(flat))
        # 3. Out of mana, casts do not sit on a 250 ms grid.
        grid=total=0
        for f in log:
            times=[x[1] for x in f if x[0]=="spend"]
            for a,b in zip(times,times[1:]):
                if b>90:
                    total+=1
                    steps=(b-a)/.25
                    grid+=abs(steps-round(steps))<1e-5
        assert total>300 and grid/total<.05,(label,"share of late casts a multiple of 250 ms after the one before",grid/total)
        report.append("%s: %.1f judgements a fight, %.1f %% of late casts on the 250 ms grid"%(label,statistics.mean(sum(1 for x in f if x[0]=="spend" and abs(x[2]-JUDGEMENT)<.01) for f in log),100*grid/total))
    # 2. Never dodged, in the set that is dodged.
    r=g.DeltaSimEngine.Run(pre,300,12345)
    assert r.abilities["Main Hand"].dodge>1 and r.abilities["Holy Strike"].dodge>.3,"the pre-raid set is dodged"
    assert r.abilities["Judgement of Command"].dodge==0 and r.abilities["Judgement of Righteousness"].dodge==0
    # The reference cases, at the working tolerance of the task: both sets within 1%, and judgement damage
    # a cast within 3% (it was 7% over in the phase 1 set).
    refs={(x["GearName"],x["Duration"],x["Buffed"]):x for x in json.loads(Path("tests/combat_refs.json").read_text(encoding="utf-8")) if x["Name"]=="unsealed_wrath"}
    errors={}
    for gear,p in (("pre",pre),("bis",bis)):
        x=refs[gear,180,True]
        r=g.DeltaSimEngine.Run(p,2400,12345) # chance alone moves one ability by 0.3 %, by 0.6 % at 600 fights
        errors[gear]=100*(r.dps/x["DPS"]-1)
        a=r.abilities["Judgement of Command"]
        wanted=x["Actions"]["20968"]
        cast=100*((a.dps/a.casts)/(wanted[1]/wanted[0])-1)
        assert abs(cast)<3,(gear,"Judgement of Command a cast against the reference",cast)
        strike=100*(r.abilities["Holy Strike"].dps/x["Actions"]["10333"][1]-1)
        assert abs(strike)<1.2,(gear,"Holy Strike against the reference",strike)
    assert all(abs(e)<1 for e in errors.values()),errors
    # 4. Hammer of Wrath over 45 s fights.
    M=g.DeltaSimProfiles
    presets={(b.style,b.tier):i for i,b in g.DeltaSimClasses.active.builds.items()}
    short=M.build(M.preset(presets["unsealed_wrath","pre"],True,"Human"),vm.table_from(dict(duration=45,durationVariation=0)))
    r=g.DeltaSimEngine.Run(short,1500,12345)
    strikes,hammer=r.abilities["Holy Strike"].casts,r.abilities["Hammer of Wrath"]
    assert strikes>4.7,("Holy Strikes in a 45 s fight, 4.89 in the reference",strikes)
    assert abs(hammer.casts-2)<.05 and hammer.crits/hammer.casts<.20,("Hammer of Wrath's crit share, 16.5 % in the reference",hammer.crits/hammer.casts)
    report.append("45 s: %.2f Holy Strikes a fight, Hammer of Wrath crits %.1f %% of the time"%(strikes,100*hammer.crits/hammer.casts))
    # 5 and 6. A Paladin without a point of hit, with and without the talent, then the enchant against a demon and against another.
    def bare(points,mob=0,enchant=None):
        b=M.preset(presets["unsealed_wrath","pre"],True,"Human")
        if enchant:b.ench[16]=enchant
        p=M.build(b,vm.table_from(dict(duration=180,durationVariation=0,target=vm.table_from(dict(level=63,armor=3731,mob=mob)))))
        assert not p.error,p.error
        p.hit,p.spellHit,p.talents.divinePrecision=0,0,points
        return g.DeltaSimEngine.Run(p,500,12345).abilities
    without,talented=bare(0),bare(2)
    for name,helped in (("Holy Strike",True),("Consecration",True),("Seal of Command",False),("Judgement of Command",False),("Main Hand",False)):
        before,after=(x[name].miss/max(1,x[name].casts+x[name].ticks) for x in (without,talented))
        assert before>.02 and (after<before-.03 if helped else abs(after-before)<.012),("Divine Precision",name,before,after)
    demon,other=bare(0,2,912),bare(0,1,912)
    assert demon["Smite Demon"].dps>1 and not other["Smite Demon"],"Demonslaying strikes demons alone"
    # 7. A cloak that gives mana, worn with a potion that gives none, serves in every fight of a series and not in the first one alone.
    b=M.preset(presets["unsealed_wrath","pre"],True,"Human");b.gear[15],b.ench[15]=9397,None;b.consumes[250953]=True
    p=M.build(b,vm.table_from(dict(duration=90,durationVariation=0,target=vm.table_from(dict(level=63,armor=3731)))))
    assert not p.error and p.potionID==250953 and p.potion,(p.error,p.potionID)
    p.mana=900
    ground=lambda n,seed:g.DeltaSimEngine.Run(p,n,seed).abilities["Consecration"].casts
    alone,series=statistics.mean(ground(1,k) for k in range(1,61)),ground(60,1)
    assert alone>1 and abs(series/alone-1)<.12,("Energy Cloak in every fight",series,alone)
    report.append("Energy Cloak beside a Dragonfire Potion: %.2f Consecrations a fight alone, %.2f in a series"%(alone,series))
    # 8. The crown, its cast, and the swings that go on.
    vm.execute(r"""
CAST={}
local plain=DeltaSimEngine.trace
function crown(p,seed)
 local out={swing={},paid={},crown={}}
 DeltaSimEngine.trace={spend=function(t) out.paid[#out.paid+1]=t end,landed=function(t,name) local l=name=="Main Hand" and out.swing or name=="Serpentbane Crown" and out.crown;if l then l[#l+1]=t end end}
 DeltaSimEngine.Run(p,1,seed);DeltaSimEngine.trace=plain
 return out
end""")
    p=case(g,vm,"pre",{1:274609});length=1.5/p.castHaste;assert 1.3<length<1.5
    for seed in range(1,13):
        log=g.crown(p,seed);swing,paid,land=(sorted(log[k].values()) for k in ("swing","paid","crown"))
        start=land[0]-length
        assert not [t for t in paid if start-1e-6<t<land[0]-1e-6] and min(abs(t-land[0]) for t in paid)<1e-6,("nothing during the cast",start,paid[:6])
        assert len([t for t in paid if t<start])<=2 and all(abs(b-a-p.mh.speed/p.hasteMult)<1e-6 for a,b in zip(swing,swing[1:])),("his swings",swing[:6])
    report.append("Serpentbane Crown: a cast of %.2f s before the first spell of the list, the swings at their pace"%length)
    # 9. Every draw is a middle one, so that nothing is critical, but those of the oil: 3 % more on the swings that follow each of its
    # first five pulses.
    mod,mul=int(g.DeltaSimEngine.MOD),int(g.DeltaSimEngine.MUL);back=pow(mul,-1,mod)
    g.draws=vm.table_from({k:int(v*mod)*back%mod for k,v in dict(plain=.5,oil=.999).items()})
    vm.execute(r"""
function vengeance(p,points)
 local E,out=DeltaSimEngine,{swing={},pulse={}}
 local streams,plain=E.Streams,E.trace
 E.Streams=function() return setmetatable({},{__index=function(_,name) return (name=="Oil of Immolation" or name:find("Consecration")) and draws.oil or draws.plain end,__newindex=function() end}) end
 E.trace={landed=function(t,name,_,dealt) local l=name=="Main Hand" and out.swing or name=="Oil of Immolation" and out.pulse;if l then l[#l+1]={t,dealt} end end}
 p.talents.vengeance=points;E.Run(p,1,1)
 E.Streams,E.trace=streams,plain
 return out
end""")
    b=M.preset(presets["unsealed_wrath","pre"],True,"Human");b.consumes[8956]=True
    p=M.build(b,vm.table_from(dict(duration=60,durationVariation=0,target=vm.table_from(dict(level=63,armor=3731)))));assert not p.error,p.error
    fed,flat=({k:[(x[1],x[2]) for x in l.values()] for k,l in g.vengeance(p,points).items()} for points in (3,None))
    seen=set()
    for (t,dealt),(_,bare) in zip(fed["swing"],flat["swing"]):
        n=min(5,sum(1 for at,_ in fed["pulse"] if at<t-.01));seen.add(n)
        assert abs(dealt/bare-1-.03*n)<1e-6,("Vengeance on a swing",t,n,dealt/bare)
    assert {0,5}<=seen and len(seen)>=3,seen
    report.append("Vengeance: a stack for each critical pulse of the Oil of Immolation, %d swings"%len(fed["swing"]))
    # 10. The same fight with and without the talent: a tenth more on every Holy blow that falls while the ground stands, nothing before.
    vm.execute(r"""
function holy(p,points)
 local E,out=DeltaSimEngine,{}
 local streams,plain=E.Streams,E.trace
 E.Streams=function() return setmetatable({},{__index=function() return draws.plain end,__newindex=function() end}) end
 E.trace={landed=function(t,name,_,dealt) out[#out+1]={t,name,dealt} end}
 p.talents.consecratedGround=points;E.Run(p,1,1)
 E.Streams,E.trace=streams,plain
 return out
end""")
    b=M.preset(presets["holy_shock","pre"],True,"Human")
    p=M.build(b,vm.table_from(dict(duration=45,durationVariation=0,target=vm.table_from(dict(level=63,armor=3731)))));assert not p.error,p.error
    under,bare=([tuple(x.values()) for x in g.holy(p,points).values()] for points in (2,None))
    first=next(t for t,name,_ in under if name=="Consecration")-1;seen=set()
    for (t,name,dealt),(_,same,plain) in zip(under,bare):
        assert name==same
        if not plain or name not in ("Seal of Command","Judgement of Command","Holy Strike","Holy Shock","Hammer of Wrath","Consecration"):continue
        assert abs(dealt/plain-(1.1 if t>first+1e-6 else 1))<1e-6,("Consecrated Ground",name,t,dealt/plain);seen.add(name)
    assert {"Judgement of Command","Holy Strike","Holy Shock","Consecration"}<=seen,seen
    report.append("Consecrated Ground: a tenth more on every Holy blow, Judgement of the Crusader included, %d kinds"%len(seen))
    # 11. A Judgement and a Holy Strike of one instant: the mana was there at the look before, or the strike goes first.
    late,first=vm.execute(r"""
local M,E=DeltaSimProfiles,DeltaSimEngine
local p=M.build(M.preset(3,true,"Human"),{duration=180,durationVariation=0});assert(not p.error and p.options.style=="holy_shock")
local late,first,plain=0,0,E.trace
for seed=1,200 do
 local fight,list=nil,{}
 E.trace={attack=function(_,_,_,_,f) fight=f end,spend=function(t,mana) list[#list+1]={t,mana,fight and fight.mana or 0} end}
 E.Run(p,1,seed)
 for i=1,#list do
  local a,b=list[i],list[i+1]
  local same=b and b[1]-a[1]<1e-6
  if same and math.abs(a[2]-81.9)<.01 and math.abs(b[2]-18)<.01 and a[3]<84.4 then late=late+1 end
  if math.abs(a[2]-18)<.01 and a[3]>=81.9 and a[3]<88 and not (i>1 and a[1]-list[i-1][1]<1e-6) then first=first+1 end
 end
end
E.trace=plain
return late,first""")
    assert late==0 and first>80,("the queued Holy Strike goes first",late,first)
    report.append("Out of mana, a queued Holy Strike went %d times before a Judgement that could be paid, never after it"%first)
    for line in report:print(line)
    print("gap to WoWSims at 2,400 fights: pre-raid %+.2f %%, phase 1 %+.2f %%"%(errors["pre"],errors["bis"]))
    print("Retribution judgements, Holy Strike, Hammer of Wrath and out-of-mana looks OK")

if __name__=="__main__":
    main()
