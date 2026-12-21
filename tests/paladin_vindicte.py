"""F3 · Retribution Paladin, Unsealed Wrath in its phase 1 set, checked against rules read in WoWSims Forever.

    python tests/paladin_vindicte.py

Read-only: it replays Lua fights and compares them with tests/combat_refs.json. What it pins down, with
the place in the reference each rule comes from (revision in RogueSim/Catalog.lua):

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
 if ok and a>0 then LOG[#LOG+1]=string.format("spend|%.6f|%.3f|0|0",self.t,a) end
 return ok
end
F.hit=function(self,name,amount,mode,...)
 if name=="Judgement of Command" or name=="Judgement of Righteousness" or name=="Holy Strike" then
  -- Without Judgement of the Crusader's share, which holy() adds at the full coefficient.
  local flat=.429*(self.debuff>self.t and self.jotc or 0)/self:multiplier("Holy")
  LOG[#LOG+1]=string.format("%s|%.6f|%.6f|%.4f|%.4f",name,self.t,amount-flat,self.sp,self.ap/(self.active.juju and 1.03 or 1))
 end
 return hit(self,name,amount,mode,...)
end
"""
JUDGEMENT=81.9  # 91 mana with Benediction 5/5.

def case(g,vm,gear):
    M=g.RogueSimProfiles
    presets={(b.style,b.tier):i for i,b in g.RogueSimClasses.active.builds.items()}
    b=M.preset(presets["unsealed_wrath",gear],True,"Human")
    p=M.build(b,vm.table_from(dict(duration=180,durationVariation=0)))
    assert not p.error,p.error
    return p

def fights(vm,g,p,count):
    out=[]
    for seed in range(1,count+1):
        vm.execute("LOG={}")
        g.RogueSimEngine.Run(p,1,seed)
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
    r=g.RogueSimEngine.Run(pre,300,12345)
    assert r.abilities["Main Hand"].dodge>1 and r.abilities["Holy Strike"].dodge>.3,"the pre-raid set is dodged"
    assert r.abilities["Judgement of Command"].dodge==0 and r.abilities["Judgement of Righteousness"].dodge==0
    # The reference cases, at the working tolerance of the task: both sets within 1%, and judgement damage
    # a cast within 3% (it was 7% over in the phase 1 set).
    refs={(x["GearName"],x["Duration"],x["Buffed"]):x for x in json.loads(Path("tests/combat_refs.json").read_text(encoding="utf-8")) if x["Name"]=="unsealed_wrath"}
    errors={}
    for gear,p in (("pre",pre),("bis",bis)):
        x=refs[gear,180,True]
        r=g.RogueSimEngine.Run(p,600,12345)
        errors[gear]=100*(r.dps/x["DPS"]-1)
        a=r.abilities["Judgement of Command"]
        wanted=x["Actions"]["20968"]
        cast=100*((a.dps/a.casts)/(wanted[1]/wanted[0])-1)
        assert abs(cast)<3,(gear,"Judgement of Command a cast against the reference",cast)
        strike=100*(r.abilities["Holy Strike"].dps/x["Actions"]["10333"][1]-1)
        assert abs(strike)<1.2,(gear,"Holy Strike against the reference",strike)
    assert all(abs(e)<1 for e in errors.values()),errors
    # 4. Hammer of Wrath over 45 s fights.
    M=g.RogueSimProfiles
    presets={(b.style,b.tier):i for i,b in g.RogueSimClasses.active.builds.items()}
    short=M.build(M.preset(presets["unsealed_wrath","pre"],True,"Human"),vm.table_from(dict(duration=45,durationVariation=0)))
    r=g.RogueSimEngine.Run(short,1500,12345)
    strikes,hammer=r.abilities["Holy Strike"].casts,r.abilities["Hammer of Wrath"]
    assert strikes>4.7,("Holy Strikes in a 45 s fight, 4.89 in the reference",strikes)
    assert abs(hammer.casts-2)<.05 and hammer.crits/hammer.casts<.20,("Hammer of Wrath's crit share, 16.5 % in the reference",hammer.crits/hammer.casts)
    report.append("45 s: %.2f Holy Strikes a fight, Hammer of Wrath crits %.1f %% of the time"%(strikes,100*hammer.crits/hammer.casts))
    for line in report:print(line)
    print("gap to WoWSims at 600 fights: pre-raid %+.2f %%, phase 1 %+.2f %%"%(errors["pre"],errors["bis"]))
    print("Retribution judgements, Holy Strike, Hammer of Wrath and out-of-mana looks OK")

if __name__=="__main__":
    main()
