"""One Hunter or Paladin reference case, technique by technique, Lua beside WoWSims.

    python tests/detail.py <build> <gear> <duration> <buffed 0|1> [fights]

build: mm bm sv sv_melee sv_weave unsealed_wrath holy_shock. gear: pre bis weapon no_trinket no_chest.
Reads tests/combat_refs.json. For the Rogue use: python tests/check.py 1000 <profile number> --detail.
The reference lists spell identifiers; tools/trace.go prints the matching fight line by line."""
import json,sys
import modules

def main(name,gear,duration,buffed,n=1000):
    data=json.loads(open("tests/combat_refs.json",encoding="utf-8").read())
    x=[r for r in data if r["Name"]==name and r["GearName"]==gear and r["Duration"]==duration and r["Buffed"]==buffed][0]
    vm=modules.load("HUNTER" if x["Pet"] else "PALADIN");g=vm.globals()
    M,E=g.DeltaSimProfiles,g.DeltaSimEngine
    presets={(b.style,b.tier):i for i,b in g.DeltaSimClasses.active.builds.items()}
    variant=gear not in ("pre","bis")
    b=M.preset(presets[name,"pre" if variant else gear],buffed,"Human")
    if variant:
        for slot,v in zip(M.slots.values(),x["Gear"]["items"]):
            b.gear[slot]=v.get("id");b.ench[slot]=v.get("enchant")
    p=M.build(b,vm.table_from(dict(duration=duration,durationVariation=0)))
    assert not p.error,p.error
    r=E.Run(p,n,12345)
    print("TOTAL lua %.1f go %.1f (%+.2f%%)   mana %d  mp5 %s  spirit %d  ap %d  rap %d"%(r.dps,x["DPS"],100*(r.dps/x["DPS"]-1),p.mana,p.mp5,p.spirit,p.ap,p.rap))
    print("LUA")
    for k,a in sorted(r.abilities.items(),key=lambda kv:-kv[1].dps):
        print("  %-28s casts %6.1f dps %7.1f  hits %5.1f crits %5.1f miss %4.1f glance %5.1f ticks %5.1f"%(k,a.casts,a.dps,a.hits or 0,a.crits or 0,(a.miss or 0)+(a.dodge or 0),a.glance or 0,a.ticks or 0))
    print("GO")
    for k,v in sorted(x["Actions"].items(),key=lambda kv:-kv[1][1]):
        if v[1]>0 or v[0]>0:print("  %-45s casts %6.1f dps %7.1f"%(k,v[0],v[1]))

if __name__=="__main__":
    a=sys.argv
    main(a[1],a[2],float(a[3]),a[4]=="1",int(a[5]) if len(a)>5 else 1000)
