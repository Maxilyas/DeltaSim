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
   (core/gcd.go), not on a fixed 250 ms grid. With the phase 1 set's Judgement every 7.5 s, the grid put
   a seal's 30 s end at the very instant a Judgement came up and that Judgement was lost.
4. Hammer of Wrath starts a global cooldown of 1 s (spell 24239) and, as a ranged hit, goes without
   Conviction's crit like Judgement of Righteousness (paladin/talents_retribution.go, EV-0249). With
   1.5 s after each of its two casts, a 45 s fight lost its fifth Holy Strike.
5. Divine Precision helps the spells that its class mask names (1310904): Holy Strike lands like Consecration and Holy
   Shock, the seals and the judgements get nothing. The published builds are at the hit cap and hid it.
6. Smite Demon, of the Demonslaying enchant, strikes demons alone (spell 13907, TargetCreatureType).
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

def case(g,vm,gear):
    M=g.DeltaSimProfiles
    presets={(b.style,b.tier):i for i,b in g.DeltaSimClasses.active.builds.items()}
    b=M.preset(presets["unsealed_wrath",gear],True,"Human")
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
    pre,bis=case(g,vm,"pre"),case(g,vm,"bis")
    assert pre.talents.improvedSeals==5 and pre.talents.sacredArbiter==1 and pre.talents.benediction==5
    assert (bis.sets[2106] or 0)>=5,"the phase 1 set judges every 7.5 s"
    improved=1.15
    report=[]
    for label,p in (("pre-raid",pre),("phase 1",bis)):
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
    for line in report:print(line)
    print("gap to WoWSims at 2,400 fights: pre-raid %+.2f %%, phase 1 %+.2f %%"%(errors["pre"],errors["bis"]))
    print("Retribution judgements, Holy Strike, Hammer of Wrath and out-of-mana looks OK")

if __name__=="__main__":
    main()
