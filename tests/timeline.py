"""Timeline of one Lua fight of a Hunter or Paladin reference case, to read beside tools/trace.go.

    python tests/timeline.py <build> <gear> <duration> <buffed 0|1> [seed] [until]

Prints each damage event with its time, and the walks of the hybrid Hunter. The seed picks the fight;
the fights of the two engines never match draw for draw, so compare the rhythm, not single events."""
import json,sys
import modules

HOOK='''
local F=RogueSimClasses.active.combat.fight
local hit,at=F.hit,F.at
TIMELINE={}
F.hit=function(self,name,...)
 local a,b=hit(self,name,...)
 TIMELINE[#TIMELINE+1]=string.format("%7.2f  %-22s %6.0f%s",self.t,name,a or 0,b and " crit" or "")
 return a,b
end
F.at=function(self,key,when,fn)
 if key=="stop" then TIMELINE[#TIMELINE+1]=string.format("%7.2f  walk %.2f -> %.2f until %.2f",self.t,self.moveFrom,self.dist,when) end
 return at(self,key,when,fn)
end
'''
def main(name,gear,duration,buffed,seed=1,until=60):
    data=json.loads(open("tests/combat_refs.json",encoding="utf-8").read())
    x=[r for r in data if r["Name"]==name and r["GearName"]==gear and r["Duration"]==duration and r["Buffed"]==buffed][0]
    vm=modules.load("HUNTER" if x["Pet"] else "PALADIN");g=vm.globals()
    M,E=g.RogueSimProfiles,g.RogueSimEngine
    presets={(b.style,b.tier):i for i,b in g.RogueSimClasses.active.builds.items()}
    variant=gear not in ("pre","bis")
    b=M.preset(presets[name,"pre" if variant else gear],buffed,"Human")
    if variant:
        for slot,v in zip(M.slots.values(),x["Gear"]["items"]):
            b.gear[slot]=v.get("id");b.ench[slot]=v.get("enchant")
    p=M.build(b,vm.table_from(dict(duration=duration,durationVariation=0)))
    assert not p.error,p.error
    vm.execute(HOOK)
    E.Run(p,1,seed)
    for line in g.TIMELINE.values():
        if float(line.split()[0])<=until:print(line)

if __name__=="__main__":
    a=sys.argv
    main(a[1],a[2],float(a[3]),a[4]=="1",int(a[5]) if len(a)>5 else 1,float(a[6]) if len(a)>6 else 60)
