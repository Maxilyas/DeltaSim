"""What a character drinks, eats and puts on its weapons. The whole raid preparation of the Hunter and the Paladin against
WoWSims (tests/ready_refs.json, tools/class_bench.go with RS_READY=1): the same statistics to the hundredth, then the
fights. Then the rule of the elixirs for every class with fights. RS_SAMPLES sets the number of fights per case, a name
of build prints its techniques beside those of the reference: python tests/ready.py sv_melee"""
import json,os,statistics,sys
from pathlib import Path
import modules
from check import luck

STATS=dict(strength=0,agility=1,intellect=3,spirit=13,ap=14,rap=15,sp=5,holy=9,mana=30,mp5=31)
PSEUDO=dict(hit=12,spellHit=13,crit=14,spellCrit=15)
def prepared(token,n,only=None):
    vm=modules.load(token);g=vm.globals();M,E=g.DeltaSimProfiles,g.DeltaSimEngine
    presets={(b.style,b.tier):i for i,b in g.DeltaSimClasses.active.builds.items()}
    errors=[]
    for x in json.loads(Path("tests/ready_refs.json").read_text(encoding="utf-8")):
        if bool(x["Pet"])!=(token=="HUNTER") or only and x["Name"]!=only:continue
        b=M.preset(presets[x["Name"],x["GearName"]],True,"Human");M.prepareRaid(b,True)
        # Nothing of this preparation pushes another part of it away.
        for k in b.consumes.keys():assert len(M.rivals(b,k))==0,(x["Name"],k)
        # A piece of the page that WoWSims does not simulate says so, one line each: Warplate of Burden since 23 December 2026.
        untold=[i for i in b.gear.values() if g.DeltaSimClasses.active.missing[i]]
        p=M.build(b,vm.table_from(dict(duration=x["Duration"],durationVariation=0)));assert not p.error and len(p.warnings)==len(untold),(x["Name"],list(p.warnings.values()))
        for z,fields in (("Stats",STATS),("Pseudo",PSEUDO)):
            for k,i in fields.items():assert abs((p[k] or 0)-x[z][i])<.01,(x["Name"],x["GearName"],k,p[k],x[z][i])
        r=E.Run(p,n,luck(x["Name"],x["GearName"],"ready"))
        error=100*(r.dps/x["DPS"]-1);errors.append(abs(error))
        print("%-15s %-4s %7.1f vs %7.1f %+5.2f%%"%(x["Name"],x["GearName"],r.dps,x["DPS"],error))
        if only:
            print("  here ",*("%s=%.1f/%.1f"%(k,a.casts,a.dps) for k,a in sorted(r.abilities.items(),key=lambda q:-q[1].dps)))
            print("  there",*("%s=%.1f/%.1f"%(k,a[0],a[1]) for k,a in sorted(x["Actions"].items(),key=lambda q:-q[1][1])))
    assert only or statistics.mean(errors)<1 and max(errors)<2.5,errors
    print(token,"with the whole raid preparation: %d cases, the same statistics, %.2f %% apart on average, %.2f %% at most OK"%(len(errors),statistics.mean(errors),max(errors)))

def warrior(n):
    """The Warrior's three builds, prepared as the reference prepares them (tests/warrior_habits_refs.json)."""
    vm=modules.load("WARRIOR");g=vm.globals();M,E=g.DeltaSimProfiles,g.DeltaSimEngine
    presets={(b.style,b.tier):i for i,b in g.DeltaSimClasses.active.builds.items()}
    cases=[x for x in json.loads(Path("tests/warrior_habits_refs.json").read_text(encoding="utf-8")) if x["GearName"]=="prepared"];assert len(cases)==3
    errors=[]
    for x in cases:
        b=M.preset(presets[x["Name"],"pre"],True,"Human");M.prepareRaid(b,True)
        drinks=x["Consumables"];wanted=set()
        for k,v in drinks.items():
            if "Imbue" not in k:wanted|=set(v if isinstance(v,list) else [v])
        assert set(b.consumes.keys())==wanted and b.stones[16]==drinks["mhImbue_id"] and b.stones[17]==drinks.get("ohImbue_id"),(x["Name"],wanted^set(b.consumes.keys()))
        p=M.build(b,vm.table_from(dict(duration=x["Duration"],durationVariation=0)));assert not p.error
        r=E.Run(p,n,luck(x["Name"],"ready"));error=100*(r.dps/x["DPS"]-1);errors.append(abs(error))
        print("%-15s      %7.1f vs %7.1f %+5.2f%%"%(x["Name"],r.dps,x["DPS"],error))
    assert max(errors)<1.5,errors
    print("WARRIOR with the whole raid preparation: the list of the reference, %.2f %% apart on average OK"%statistics.mean(errors))

KIND={8928:("IP",6),8985:("DP",4),20844:("DP",5)}
def poisons(n):
    """The pairs of poisons against WoWSims (tests/poison_refs.json, tools/poison_test.go), then what the reference leaves
    out: a rank for each hand, one debuff for both."""
    vm=modules.load("ROGUE");g=vm.globals();M,E=g.DeltaSimProfiles,g.DeltaSimEngine
    talents=g.DeltaSimCharacter.ParseTalentString("005302011-320003-005220231301221151")
    def sheet(main,off,mh,oh):
        b=M.preset(7,True);M.prepareRaid(b,True);b.talents=talents;b.options=vm.table_from({})
        b.gear[16],b.gear[17],b.ench[16],b.ench[17]=main,off,1900,803
        b.poisons=vm.table_from({h:vm.table_from(dict(kind=q[0],rank=q[1])) for h,q in (("mh",mh),("oh",oh)) if q})
        p=M.build(b,vm.table_from(dict(duration=180,durationVariation=5)));assert not p.error,p.error
        return p
    rows=json.loads(Path("tests/poison_refs.json").read_text(encoding="utf-8"));assert len(rows)==14
    for start in (0,7):
        base=None
        for x in rows[start:start+7]:
            r=E.Run(sheet(x["Main"],x["Off"],KIND[x["MH"]],KIND[x["OH"]]),n,luck("poisons",start))
            base=base or (r.dps,x["DPS"])
            here,there=r.dps-base[0],x["DPS"]-base[1]
            thrown=[a.casts if a else 0 for a in (r.abilities["Instant Poison"],r.abilities["Deadly Poison"])]
            print("%d + %d  %s%d / %s%d  %7.1f vs %7.1f   gain %+6.1f vs %+6.1f"%(x["Main"],x["Off"],*KIND[x["MH"]],*KIND[x["OH"]],r.dps,x["DPS"],here,there))
            assert abs(r.dps/x["DPS"]-1)<.006 and abs(here-there)<5
            for a,b in zip(thrown,(x["Instant"][0],x["Deadly"][0])):assert abs(a-b)<=.03*b+.5,(a,b)
            stacks=r.abilities["Deadly Poison"] and r.abilities["Deadly Poison"].stacks or 0
            assert stacks*3/r.duration<=5
    def dps(mh,oh):return E.Run(sheet(13361,12535,mh,oh),200,5).dps
    # A first rank of Deadly Poison beside the fourth is worth an empty hand, never the fourth itself.
    empty=dps(None,("DP",4))
    assert abs(dps(("DP",1),("DP",4))-empty)<1e-9 and dps(("DP",4),("DP",4))>empty+10
    # Each hand throws its own rank of Instant Poison.
    ladder=[dps(("IP",k),("IP",6)) for k in (1,4,6)];assert ladder[0]<ladder[1]<ladder[2]
    print("Poisons: 14 pairs as in WoWSims, within 0.6 % and 5 DPS on a gain; a rank for each hand, one debuff for both OK")

def elixirs(token):
    """Each statistic counts its strongest elixir, scroll or Juju alone. Flasks, food and the others add up (ruling R-0054)."""
    vm=modules.load(token)
    vm.execute('''
local M,db=DeltaSimProfiles,DeltaSimCatalog
-- No talent: some raise a statistic by a part of itself.
local base=M.preset(1,false,"Human");base.loose,base.talents=true,{}
local function read(list,buffs)
 local b=M.copy(base);b.buffs=buffs or {};b.consumes={}
 for _,id in ipairs(list) do assert(db.consumes[id],id);local ok,err=M.toggleFood(b,id);assert(ok and b.consumes[id],err) end
 for _,id in ipairs(list) do assert(b.consumes[id],"pushed away: "..id) end
 local p=M.build(b,{duration=60,durationVariation=0});assert(not p.error,p.error);return p
end
local none=read({})
local function gain(key,list,buffs) local a,b=read(list,buffs)[key],read({},buffs)[key];return math.floor((a-b)*100+.5)/100 end
if none.strength then
 -- Elixir of the Mongoose, then Greater Agility: 25 Agility once. Juju Power beats Greater Strength and the scroll.
 assert(gain("agility",{13452})==25 and gain("agility",{13452,9187})==25 and gain("agility",{9187})==25)
 assert(gain("strength",{12451})==30 and gain("strength",{12451,9206,10310})==30 and gain("strength",{9206,10310})==25)
 -- Ferocity beside the Mongoose: its Strength, no more Agility.
 assert(gain("strength",{13452,250350})==18 and gain("agility",{13452,250350})==25)
 -- Juju Might and Firewater: the stronger one. R.O.I.D.S. and food add up with everything.
 local power=none.power and "power" or "ap"
 assert(gain(power,{12460,12820})==gain(power,{12460}) and gain(power,{12820})<gain(power,{12460}))
 assert(gain("strength",{12451,8410})==55 and gain("agility",{13452,8412})==50)
 -- One critical strike of 2 % for the five elixirs that give it: they cannot even stand side by side.
 local b=M.copy(base);b.consumes={[13452]=true};M.toggleFood(b,250351);assert(not b.consumes[13452] and b.consumes[250351])
 -- As many elixirs as wanted.
 read({13452,9206,9187,250335,247755})
end
if none.intellect then
 -- Arcane Intellect gives more than any elixir: they add nothing beside it.
 local id=db.consumes[250328] and 250328 or 9179
 assert(gain("intellect",{id})==25 and gain("intellect",{id,10308})==25 and gain("intellect",{id},{arcaneIntellect=true})==0)
end
if none.spirit then assert(gain("spirit",{250347})>=18 and gain("spirit",{250347},{prayerOfSpirit=true})==0) end
''',name="elixirs "+token)
    print(token,"elixirs: the strongest of each statistic, beside flasks, food and the others OK")

def shelf(token):
    """Mana, Spirit, Holy and mana every five seconds of every consumable, as in the database of the reference."""
    vm=modules.load(token);rows=vm.globals().DeltaSimCatalog.consumes
    n=0
    for c in json.loads(Path(".ref/forever/assets/database/db.json").read_text(encoding="utf-8"))["consumables"]:
        row=rows[c["id"]]
        if row is None:continue
        plain,oil=[(q.get("unitStats",{}).get("stats") or [])+[0]*40 for q in (c,c.get("temporaryEnchant",{}))]
        for word,i in dict(holy=9,spi=13,mana=30,mp5=31).items():
            assert (row.stats[word] or 0)==plain[i]+oil[i],(token,c["id"],c["name"],word,row.stats[word],plain[i]+oil[i]);n+=1 if plain[i]+oil[i] else 0
    print(token,"consumables:",n,"numbers of mana, Spirit and Holy, as in the reference OK")

if __name__=="__main__":
    import parallel
    names=[a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".zip")]
    n=int(os.getenv("RS_SAMPLES","600"))
    if names:
        for name in names:prepared("PALADIN" if name in ("unsealed_wrath","holy_shock") else "HUNTER",n,name)
    else:parallel.run("ready",[("prepared",(t,n)) for t in ("HUNTER","PALADIN")]+[("warrior",(n,)),("poisons",(n,))]+[("elixirs",(t,)) for t in ("ROGUE","HUNTER","PALADIN","WARRIOR","MAGE","PRIEST","SHAMAN","DRUID","WARLOCK")]+[("shelf",(t,)) for t in ("HUNTER","PALADIN")])
