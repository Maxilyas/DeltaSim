"""The classes that fight with spells beside WoWSims Forever: the sheet of each stored case, its profile, its fights.
combat_check, multi_check, varied_check and the test of each class (mage) read this file. A new class adds its line to
CLASSES and its four files of references, which tools/caster_bench.go writes. Rows can also change the talents of a page, or
one habit (WAYS): the Priest has two more files of those.

python tests/casters.py swaps MAGE    the changes of gear of the last file, for RS_SWAPS of that tool
python tests/casters.py ways DRUID    the same for RS_WAYS, talents and habits"""
import json,statistics,sys
from pathlib import Path
import modules
from check import luck
# One file for each kind: the release measures them side by side. tools/proof.py reads them.
def results(kind):return Path("tests/caster_%sresults.json"%(kind and kind+"_"))
# The builds of the runner and those of the addon.
CLASSES={"MAGE":("mage",dict(arcane="arcane",arcane_fire="arcaneFire",fire="fire",ffb="frostfire",frost="frost",frost_med="frostMana")),
 "PRIEST":("priest",dict(shadow="shadow")),
 "PRIEST.smite":("smite",dict(smite="smite")),
 "SHAMAN":("shaman",dict(tide="elemental",focus="focus")),
 "DRUID":("druid",dict(balance="balance")),
 "WARLOCK":("warlock",dict(sm_ruin="ruin",aff_wrack="wrack",demo_fire_brand="demoFire",demo_shadow_brand="demoShadow",destro="destruction"))}
# How many fights of WoWSims stand behind each case, then behind each change of gear (tools/refresh.py).
TRIALS={"MAGE":(4000,4000),"PRIEST":(10000,10000),"PRIEST.smite":(10000,10000),"SHAMAN":(4000,8000),"DRUID":(4000,4000),"WARLOCK":(4000,4000)}
WAYS={"PRIEST":dict(noDeath=True,noPlague=True,embrace=True,flay=2),"PRIEST.smite":dict(noDeath=True,noPlague=True,penance=True)}
# The habit that a player gives up when the lines of the list that cast this spell are left out (RS_WAYS of the runner).
# Then another rank of a spell, and an Innervate given to somebody else.
HABITS={"DRUID":{"-9835":{"noMoonfire":True},"-24977":{"noSwarm":True},"-9876":{"noStarfire":True},"-29166":{"innervate":"never"},"-17402":{"noHurricane":True},"9876>25298":{"bookStarfire":True},"gift":{"innervate":"gift"}}}
# What somebody of the raid casts on him.
RAID={"innervates","powerInfusions"}
def cases(token,kind=""):
    """kind: "" one target, "multi", "varied" or "gear". For the Druid "ways", other talents and habits, for the Priest
    "talents" or "habits": a class can lack those."""
    file=Path("tests/%s_%srefs.json"%(CLASSES[token][0],kind and kind+"_"))
    return [] if kind=="ways" and not file.exists() else json.loads(file.read_text(encoding="utf-8"))
def load(token):
    """WoWSims uses two trinkets of one cooldown in the order of their slots, DeltaSim in the best order (UseOrder.lua):
    the comparison follows the slots."""
    vm=modules.load(token);vm.execute("DeltaSimUseOrder.sort=function() end")
    return vm
def sheet(vm,token,x):
    g=vm.globals();M=g.DeltaSimProfiles
    builds={(b.name.split(".")[1],b.tier):i for i,b in g.DeltaSimClasses.active.builds.items()}
    name=CLASSES[token][1][x["Name"]]
    b=M.preset(builds.get((name,x["GearName"])) or builds[name,"pre"],x["State"]!="solo",x["Race"])
    # The addon changes list with the length of the fight and the number of enemies: the reference plays that of the page.
    if token in ("MAGE","WARLOCK"):b.options.style=name
    for slot,v in zip(M.slots.values(),x["Gear"]["items"]):
        b.gear[slot]=v.get("id") or None;b.ench[slot]=v.get("enchant") or None;b.suffix[slot]=v.get("random_suffix") or None
    # What a case of the Warlock changes beside his pieces: the demon that is out, the one that is gone, the curse.
    for word,v in (q.split("=") for q in x["GearName"].split(",") if "=" in q):
        if word in ("demon","gift"):b.options[word]="none" if v=="NoSummon" else v
        elif word=="curse":b.options.noCurse=v=="NoCurse" or None
    if x.get("Way"):
        for part in x["Way"].split(","):
            if part in RAID:b.buffs[part]=True
            elif part in HABITS[token]:
                for word,value in HABITS[token][part].items():b.options[word]=value
            else:assert "=" in part or part in (x["State"],"%gs"%x["Duration"]),part # a talent, or the case itself
    if x["State"]=="full":
        c=x["Consumes"]
        # What the page of the class drinks, eats, throws and puts on its weapon: each page picks some of them.
        for i in (*(c.get(k) for k in ("flask_id","food_id","conjured_id","explosive_id","resource_pot_id","offensive_pot_id","mh_weapon_imbue_id")),*c["elixir_ids"],*c.get("extra_ids",())):
            if i:b.consumes[i]=True
        b.stones[16]=c["mhImbue_id"]
    talents=g.DeltaSimCharacter.ParseTalentString(x["Talents"])
    if g.DeltaSimCharacter.TalentString(talents)!=g.DeltaSimCharacter.TalentString(b.talents):b.talents,b.loose=talents,True
    if x["GearName"] in WAYS.get(token,()):b.options[x["GearName"]]=WAYS[token][x["GearName"]]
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
            if kind=="ways":r["gear"]=x.get("Way") or r["gear"]
            if kind in ("gear","ways"):
                one=base.setdefault((r["name"],r["state"],r["duration"]),r) # the first row of a build is the sheet that the others change
                r["delta"],r["reference"]=r["lua"]-one["lua"],r["go"]-one["go"]
            print("%s %-11s %-9s %-4s %-17s %3d s x%d  %7.1f vs %7.1f %+5.2f%%"%(token,r["name"],r["gear"][:40],r["state"],r["race"],r["duration"],r["targets"],r["lua"],r["go"],r["error"])
                +("   change %+6.1f vs %+6.1f"%(r["delta"],r["reference"]) if "delta" in r else ""))
        errors=[abs(r["error"]) for r in rows if r["token"]==token]
        if errors:print(token,kind or "one target",len(errors),"mean abs error %.2f%% max %.2f%%"%(statistics.mean(errors),max(errors)))
    if keep:save(kind,rows)
    return rows
def swaps(token):return ";".join("%s %s"%(x["Name"],x["GearName"]) for x in cases(token,"gear") if "=" in x["GearName"])
def ways(token):return ";".join("%s %s"%(x["Name"],x["Way"]) for x in cases(token,"ways") if x.get("Way"))
def save(kind,rows):
    assert all(r["n"]==1000 for r in rows) and all(abs(r["error"])<2 for r in rows)
    # A change that counts goes the same way in both engines.
    assert all(r["delta"]*r["reference"]>0 for r in rows if "delta" in r and abs(r["reference"])>=5)
    results(kind).write_text(json.dumps(rows,indent=1,ensure_ascii=False)+"\n",encoding="utf-8")
if __name__=="__main__":print((ways if sys.argv[1]=="ways" else swaps)(sys.argv[2]))
