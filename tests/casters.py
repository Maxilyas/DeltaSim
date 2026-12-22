"""The classes that fight with spells beside WoWSims Forever: the sheet of each stored case, its profile, its fights.
combat_check, multi_check, varied_check and the test of each class (mage) read this file. A new class adds its line to
CLASSES and its four files of references, which tools/caster_bench.go writes.

python tests/casters.py swaps MAGE    the changes of gear of the last file, for RS_SWAPS of that tool"""
import json,statistics,sys
from pathlib import Path
import modules
from check import luck
# One file for each kind: the release measures them side by side. tools/proof.py reads them.
def results(kind):return Path("tests/caster_%sresults.json"%(kind and kind+"_"))
# The builds of the runner and those of the addon.
CLASSES={"MAGE":("mage",dict(arcane="arcane",arcane_fire="arcaneFire",fire="fire",ffb="frostfire",frost="frost",frost_med="frostMana"))}
def cases(token,kind=""):
    """kind: "" one target, "multi", "varied" or "gear"."""
    return json.loads(Path("tests/%s_%srefs.json"%(CLASSES[token][0],kind and kind+"_")).read_text(encoding="utf-8"))
def load(token):
    """WoWSims uses two trinkets of one cooldown in the order of their slots, DeltaSim in the best order (UseOrder.lua):
    the comparison follows the slots."""
    vm=modules.load(token);vm.execute("DeltaSimUseOrder.sort=function() end")
    return vm
def sheet(vm,token,x):
    g=vm.globals();M=g.DeltaSimProfiles
    builds={(b.name.split(".")[1],b.tier):i for i,b in g.DeltaSimClasses.active.builds.items()}
    b=M.preset(builds[CLASSES[token][1][x["Name"]],x["GearName"] if x["GearName"]=="bis" else "pre"],x["State"]!="solo",x["Race"])
    for slot,v in zip(M.slots.values(),x["Gear"]["items"]):
        b.gear[slot]=v.get("id") or None;b.ench[slot]=v.get("enchant") or None
    if x["State"]=="full":
        c=x["Consumes"]
        for i in (c["flask_id"],c["food_id"],c["resource_pot_id"],c["mh_weapon_imbue_id"],*c["elixir_ids"]):b.consumes[i]=True
        b.stones[16]=c["mhImbue_id"]
    return b
def profile(vm,token,x,variation=0):
    M=vm.globals().DeltaSimProfiles;target=M.copy(M.target)
    if (x.get("Targets") or 1)>1:target["count"]=x["Targets"]
    p=M.build(sheet(vm,token,x),vm.table_from(dict(duration=x["Duration"],durationVariation=variation,target=target)))
    assert not p.error,(x["Name"],x["GearName"],p.error)
    return p
def fight(vm,token,x,n,variation=0):
    r=vm.globals().DeltaSimEngine.Run(profile(vm,token,x,variation),n,luck(token,x["Name"],x["Duration"],x["State"]))
    return dict(token=token,name=x["Name"],gear=x["GearName"],state=x["State"],race=x["Race"],duration=x["Duration"],targets=x.get("Targets") or 1,
        lua=r.dps,go=x["DPS"],error=100*(r.dps/x["DPS"]-1),n=n,wowN=x["N"],revision=x["Revision"],
        actions={k:[a.casts,a.dps] for k,a in sorted(r.abilities.items())})
def compare(kind,n,only=None,keep=False):
    """The rows of one kind for every class: printed, saved on request, then returned."""
    rows=[]
    for token in CLASSES:
        vm=load(token);base={}
        for x in cases(token,kind):
            if only and x["Name"]!=only:continue
            r=fight(vm,token,x,n,5 if kind=="varied" else 0);rows.append(r)
            if kind=="gear":
                one=base.setdefault(r["name"],r) # the first row of a build is the sheet that the others change
                r["delta"],r["reference"]=r["lua"]-one["lua"],r["go"]-one["go"]
            print("%s %-11s %-9s %-4s %-17s %3d s x%d  %7.1f vs %7.1f %+5.2f%%"%(token,r["name"],r["gear"][:40],r["state"],r["race"],r["duration"],r["targets"],r["lua"],r["go"],r["error"])
                +("   change %+6.1f vs %+6.1f"%(r["delta"],r["reference"]) if kind=="gear" else ""))
        errors=[abs(r["error"]) for r in rows if r["token"]==token]
        print(token,kind or "one target",len(errors),"mean abs error %.2f%% max %.2f%%"%(statistics.mean(errors),max(errors)))
    if keep:save(kind,rows)
    return rows
def swaps(token):return ";".join("%s %s"%(x["Name"],x["GearName"]) for x in cases(token,"gear") if "=" in x["GearName"])
def save(kind,rows):
    assert all(r["n"]==1000 for r in rows) and all(abs(r["error"])<2 for r in rows)
    # A change of gear that counts goes the same way in both engines.
    assert all(r["delta"]*r["reference"]>0 for r in rows if kind=="gear" and abs(r["reference"])>=5)
    results(kind).write_text(json.dumps(rows,indent=1,ensure_ascii=False)+"\n",encoding="utf-8")
if __name__=="__main__":print(swaps(sys.argv[2]))
