"""Independent checks for catalog coverage and live game identifiers used by the interface."""
from pathlib import Path
import json,re,os
from check import runtime
l=runtime()
g=l.globals()
d=json.loads(Path(".ref/forever/assets/database/db.json").read_text(encoding='utf-8'))
c=g.DeltaSimCatalog
sources=g.DeltaSimSources
l.execute(Path('DeltaSim/Release.lua').read_text(encoding="utf-8"))
release=sources.release
assert release.phases[release.current] and not release.phases[release.unknown]
assert all(n==release.unknown or release.phases[n] for n in sources.phases.values())
assert Path('DeltaSim/Catalog.lua').read_text(encoding="utf8").split()[4] in Path('DeltaSim/Release.lua').read_text(encoding="utf8")

items=c['items']
loaded=set(items.keys())
def eligible(i):
    if i.get('classAllowlist') and 4 not in i['classAllowlist']:return False
    if i.get('reqLvl',0)>60 or i.get('armorType',0)>2:return False
    k=i.get('type',0)
    if k==13:return i.get('weaponType') in (1,2,3,4,5,9) and i.get('handType') in (1,2,3)
    if k==14:return i.get('rangedWeaponType') in (1,2,3,4)
    return 0<k<13
expected={i['id'] for i in d['items'] if eligible(i)}
assert expected==loaded,sorted(expected^loaded)[:20]
# Area bonuses ("biomes"), read again from the database by position: one number per area and statistic.
def places(i,number=lambda v:v):
    out={}
    for e in i['scalingOptions']['0'].get('areaStats',[]):
        unit=e['unitStats']
        for pos,name in [(0,'str'),(5,'sp'),(12,'pierce'),(14,'ap'),(15,'rap'),(18,'cr'),(23,'block'),(31,'mp5'),(32,'res')]:
            v=(unit.get('stats',[])+[0]*40)[pos]
            if v:out[e['areaType'],name]=v
        for pos,name in [(14,'crit'),(15,'sc'),(25,'rcrit')]:
            v=(unit.get('pseudoStats',[])+[0]*40)[pos]
            if v:out[e['areaType'],name]=v
    return out
def listed(row):return {(a,k):v for a,st in (row.areas.items() if row.areas else []) for k,v in st.items()}
# "World Drop" is no place: those pieces change hands, and the addon says the auction house by itself.
def known(i):return [s for s in i.get('sources',[]) if s!={'drop':{'otherName':'World Drop'}}]
traded=set(sources.traded.split()) if isinstance(sources.traded,str) else {str(k) for k in sources.traded.keys()}
rates=placed=0
for i in d['items']:
    if i['id'] not in loaded:continue
    k=i['id']
    assert items[k].phase==i['phase']
    assert bool(sources['items'][k])==bool(known(i)),k
    if i.get('sources') and not known(i):assert str(k) in traded or i.get('bindType')!=2,k
    assert listed(items[k])==places(i),(k,listed(items[k]),places(i))
    placed+=bool(places(i))
    raw=i["scalingOptions"]["0"].get("stats",{})
    for pos,name in [(0,'str'),(1,'agi'),(14,'ap'),(17,'hr'),(18,'cr'),(19,'haste'),(20,'arp')]:
        assert (items[k].stats[name] or 0)==raw.get(str(pos),0),(k,name)
    a=g.DeltaSimItems['items'][k]
    if not a or not a.procs:continue
    for v in i.get("itemEffects",[]):
        ppm=v.get("proc",{}).get("ppm")
        if not ppm:continue
        for r in a.procs.values():
            if r.spell==v['buffId'] and r.ppm:
                assert r.ppm==ppm,(k,r.ppm,ppm)
                rates+=1
assert rates>100 and placed==23,(rates,placed)
assert len(list(c.suffixes.keys()))==len(d['randomSuffixes'])
spells={}
for e in d['enchants']:
    if e.get('classAllowlist') and 4 not in e['classAllowlist']:continue
    if 'Enchant 2H Weapon' in e['name'] or e.get('enchantType') in (1,2,4):continue
    assert len(e['applySpellIds'])==1,e['name']
    spell=e["applySpellIds"][0]
    assert spell not in spells
    spells[spell]=e
assert len(spells)==len(c.enchants)
for e in c.enchants.values():
    data=spells.pop(e.apply)
    assert e.id==data["effectId"] and e.spell==data["spellId"] and e.phase==data['phase']
    for pos,name in [(0,'str'),(1,'agi'),(14,'ap'),(17,'hr'),(18,'cr')]:
        st=data["unitStats"]["stats"]
        assert (e.stats[name] or 0)==(st[pos] if pos<len(st) else 0)
assert not spells
# Kits and scopes cost one of themselves. The reagents of an enchant are never stored: the client gives them.
kits={e['applySpellIds'][0]:e['itemId'] for e in d['enchants'] if e.get('itemId') and ('Armor Kit' in e['name'] or 'Scope' in e['name'])}
for spell,mats in sources.costs.items():assert list(mats.values())==[kits[spell],1],spell
assert len(list(sources.costs.keys()))>15 and not sources.costs[20034]
toc=Path('DeltaSim/DeltaSim.toc').read_text(encoding="utf-8-sig")
version=re.search(r'## Version: ([\d.]+)',toc)[1]
assert f'build="{version}"' in Path('DeltaSim/Auto.lua').read_text(encoding='utf8')
l.execute(Path('DeltaSim/Areas.lua').read_text(encoding="utf-8"))
areas=g.DeltaSimAreas
zones={z['id']:z for z in d['zones']}
assert {k:list(v.values()) for k,v in areas.zones.items()}=={k:sorted(z['areaTypes']) for k,z in zones.items() if z.get('areaTypes')}
assert dict(areas.kind)=={k:z['instanceType'] for k,z in zones.items() if z.get('instanceType')}
assert dict(areas.parent)=={k:z['parentZoneId'] for k,z in zones.items() if z.get('parentZoneId')}
assert set(areas.bosses.keys())==set(sources.bosses.keys()) and areas.bosses[10184]==2159 and all(areas.zones[z] for z in areas.bosses.values())
flasks=[(c['id'],z) for c in d['consumables'] for z in c.get('zoneStats',[])]
assert len(flasks)==4 and all(set(z['zoneIds'])==set(areas.flasks.keys())==set(list(c.consumes[k].zone.values())[0].zoneIds.values()) for k,z in flasks)
assert not any('areaTypes' in x or 'areaStats' in json.dumps(x) for x in d['consumables']+d['enchants']+d['randomSuffixes'])
# Every item for which WoWSims lists an area has its bonus, on its row, by effect or by set.
for i in d['items']:
    found={e['areaType'] for e in i['scalingOptions']['0'].get('areaStats',[])}|set(areas['items'][i['id']].areas.values() if areas['items'][i['id']] else [])
    for rule in (areas.sets[i.get('setId')] or {}).values():found|=set(rule.areas.values())
    assert set(i.get('areaTypes',[]))<=found and (found==set(i.get('areaTypes',[])) or i['id']==278224),(i['id'],found)
print("WoWSims data verified",len(loaded),"items,",placed,"with area stats,",len(list(areas['items'].keys())),"area effects,",len(c.enchants),"enchant spells,",rates,"trigger rates,",len(list(sources.costs.keys())),"kits and scopes")
# Every raid, dungeon and stage of the map has a picture, and each picture is an icon of the client.
import re
emblems=Path("DeltaSim/Emblems.lua").read_text(encoding="utf-8")
known={row.get("icon","").lower() for part in ("itemIcons","spellIcons","items") for row in d[part]}
used=set(re.findall(r'"([a-z0-9_]+)"',emblems))
assert used<=known,sorted(used-known)
drawn={int(n) for n in re.findall(r"\[(\d+)\]=",emblems)}
seen={src[2] for row in dict(sources['items']).values() for src in row.values() if src[1]<=2}
# Another entrance of the same place takes its name and its picture from it (Goals.lua).
left=sorted(z for z in seen&set(dict(sources.kind)) if z not in drawn)
print("Emblems: %d pictures, all of the client; instances without one: %s"%(len(used),left or "none"))
assert not left
# The peoples of each class, and what each of them changes on a character without equipment or talents.
import modules
capabilities=Path(".ref/forever/ui/sim/player/classes/capabilities_auto_gen.ts").read_text(encoding="utf-8")
allowed={a.upper():re.findall(r"Race\.Race(\w+)",b) for a,b in re.findall(r"\[Class\.Class(\w+)\]: \[(Race\.[^\]]*)\]",capabilities)}
assert len(allowed)==9,allowed.keys()
base=Path(".ref/forever/sim/core/base_stats.go").read_text(encoding="utf-8")
def table(text):return {k:{s:int(n) for s,n in re.findall(r"stats\.(\w+):\s*(-?\d+)",v)} for k,v in re.findall(r"proto\.\w+?_(?:Race|Class)(\w+):\s*(?:stats\.Stats)?\{([^}]*)\}",text)}
offsets,bare=table(base[base.index("var RaceOffsets"):base.index("var ClassBaseStats")]),table(base[base.index("var ClassBaseStats"):])
people=0
for token,races in allowed.items():
    vm=modules.load(token) if token!="ROGUE" else modules.load("ROGUE");g=vm.globals();M=g.DeltaSimProfiles
    assert list(M.races.values())==races,(token,list(M.races.values()),races)
    if not g.DeltaSimClasses.active.engine:continue
    for race in races:
        b=M.preset(1,False,race);b.loose=True;b.talents=vm.table_from({});b.gear=vm.table_from({k:v for k,v in b.gear.items() if k in (16,17,18)});b.ench=vm.table_from({})
        b.suffix,b.buffs=vm.table_from({}),vm.table_from({})
        p=M.build(b,vm.table_from(dict(duration=60,durationVariation=0)))
        for j,(field,name,key) in enumerate((("strength","Strength","str"),("agility","Agility","agi"),("intellect","Intellect","int"),("spirit","Spirit","spi"))):
            if p[field] is None:continue
            value=bare[token.capitalize()][name]+offsets[race].get(name,0)+sum((g.DeltaSimCatalog['items'][i].stats[key] or 0) for i in b.gear.values())
            # A caster uses Headmaster's Charge just before the fight: its sheet holds the twenty points (CasterProfiles.lua).
            if name=="Intellect" and b.gear[16]==13937:value+=20
            if name=="Spirit" and race=="Human":value=int(value*1.1+1e-8)
            assert p[field]==value,(token,race,name,p[field],value);people+=1
print("Peoples: nine classes as in the character creation, %d base statistics as in the reference OK"%people)
# Whose side a piece is on. The Horde's honor weapons are no goal for an Alliance player, and what a creature of the Alliance
# carries is for the Horde alone (PREY, in tools/gear.py).
import sys
sys.path.append('tools')
from gear import PREY
gear=Path("DeltaSim/Gear.lua").read_text(encoding="utf-8")
sides={}
for text in gear.split("[==[")[1:]:
    # A piece of Gear.lua says its side in the group that it shares, c.
    groups=[re.search(r"faction=([12])",c) for c in re.findall(r"k\{([^{}]*)\}",text.split("\n",2)[1])]
    for n,k in re.findall(r"\ni\[(\d+)\]=m\(.*?,c\[(\d+)\]\)",text):
        if groups[int(k)-1]:sides[int(n)]=int(groups[int(k)-1][1])
assert (sides[12584],sides[272452],sides[23467])==(1,2,2) and not any(k in sides for k in (15411,11815,13965,13361,12535))
both=0
for i in d['items']:
    ways={a.get('faction') or PREY.get(a.get('npcId')) or 0 for s in i.get('sources',[]) for k,a in s.items() if k!='pvp'}
    if i['id'] in sides and not i.get('factionRestriction'):assert not ways or ways=={sides[i['id']]},(i['id'],i['name'],ways)
    if ways=={1,2} or 0 in ways:both+=1
print("Sides: %d pieces for one side only, none that the other side can get, %d open to both OK"%(len(sides),both))
# The level of each stone and oil that the workshop lists below level 60.
asks=dict((int(a),int(b)) for a,b in re.findall(r"\[(\d+)\]=(\d+)",re.search(r"^local asks=\{(.*?)\}",Path("DeltaSim/RoomPieces.lua").read_text(encoding="utf-8"),re.M)[1]))
levels={c['id']:c['lvl'] for c in d['consumables'] if c.get('type')==6}
assert asks=={k:levels[k] for k in asks} and not [c['name'] for c in d['consumables'] if c.get('type')==6 and c['lvl']<50 and c['id'] not in asks],[c['name'] for c in d['consumables'] if c.get('type')==6 and c['id'] not in asks]
print("Stones and oils: %d, each at the level of the database OK"%len(asks))
# An effect whose spell states no defense type always lands and crits at the class's base chance alone (shared_utils.go,
# procDamageSpell; items_trinkets.go for the cloud): `plain` marks them, among the effects of pieces and the explosives.
heads={int(k):v for k,v in re.findall(r"^\t\{ID: (\d+), (.*(?:\n\t\t.*)*)",Path(".ref/forever/sim/core/spelldata/spells_auto_gen.go").read_text(encoding="utf-8"),re.M)}
def bare(spell):
    """No defense type, and a blow alone or a damage over time alone: the reference keeps the usual table for a spell with both."""
    row=heads[spell]
    return "DefenseType:" not in row.split("Effects:")[0] and ("E_SCHOOL_DAMAGE," in row)!=("A_PERIODIC_DAMAGE," in row)
bold,rolled=[],0
for id,i in g.DeltaSimItems["items"].items():
    for p in (i.procs or {}).values() if i.procs else []:
        if p.kind=="damage" and p.spell:
            rolled+=1
            if p.plain:bold.append(id)
            assert bool(p.plain)==bare(p.spell),(id,i.name,p.spell)
    u=i.onUse
    if u and u.pulses:
        rolled+=1;fired=int(re.search(r"TriggerID: (\d+)",heads[u.spell])[1])
        if u.plain:bold.append(id)
        assert bool(u.plain)==bare(fired),(id,i.name,fired)
for i in d["consumables"]:
    row=c.consumes[i["id"]]
    if row and row.damage and i.get("itemEffects"):
        rolled+=1;spell=i["itemEffects"][0]["buffId"]
        if row.plain:bold.append(i["id"])
        assert bool(row.plain)==bare(spell),(i["id"],row.name,spell)
print("Effects without a defense type: %d of %d (%s) OK"%(len(bold),rolled,", ".join(map(str,sorted(bold)))))
# What starts the swings again when it is used (tests/swings.py): `restarts` marks the drinks that burn, the explosives and, for each engine
# further down, the pieces, as the row of their spell says it.
from source_rows import restarts
again=[i["id"] for i in d["consumables"] if i.get("damages") and i.get("itemEffects") and restarts(heads[i["itemEffects"][0]["buffId"]].split("\n")[0]) and c.consumes[i["id"]]]
assert sorted(again)==sorted(k for k,row in c.consumes.items() if row.restarts)==[1399,1402,8956],again
# How many enemies each thrown effect reaches (Engine.lua, E.reach), against the row of its spell: an area or a chain, its limit, what a
# jump keeps, a shared amount (shared_utils.go, calcMultiTargetDamageOnAll). Every damage of our tables is asked, both ways.
AREA={15,16,24,54,104,110,115,126,129,134} # resolve_spell.go, areaEnemyTargets
named=re.search(r"var areaEnemyTargets = (.*?)\n\}\)",Path(".ref/forever/sim/core/spelldata/resolve_spell.go").read_text(encoding="utf-8"),re.S)[1]
assert set(re.findall(r"TARGET_\w+",named))=={"TARGET_UNIT_SRC_AREA_ENEMY","TARGET_UNIT_DEST_AREA_ENEMY","TARGET_UNIT_SRC_AREA_FURTHEST_ENEMY","TARGET_UNIT_CASTER_AREA_ENEMY_CLUMP","TARGET_UNIT_RECT_CASTER_ENEMY","TARGET_UNIT_LINE_CASTER_TO_DEST_ENEMY"},"the targets that make an area changed"
returning={int(n) for n in re.findall(r"ChainOrders\[(\d+)\]",Path(".ref/forever/sim/common/forever/items_weapons.go").read_text(encoding="utf-8"))}
def reach(spell):
    fired=re.search(r"TriggerID: (\d+)",heads[spell]) if "E_SCHOOL_DAMAGE," not in heads[spell] and "A_PERIODIC_DAMAGE," not in heads[spell] else None
    head,_,body=heads[int(fired[1]) if fired else spell].partition("Effects:")
    rows=re.findall(r"\{ID: \d+, SpellID: \d+.*",body)
    hits=[r for r in rows if "E_SCHOOL_DAMAGE," in r] or [r for r in rows if "A_PERIODIC_DAMAGE," in r]
    if not hits:return None
    one=hits[0]
    chain=int((re.search(r"ChainTargets: (\d+)",one) or [0,0])[1])
    targets=re.search(r"ImplicitTarget\{(\d+), (\d+)\}",one)
    if targets and AREA&{int(targets[1]),int(targets[2])}:
        out={}
        most=re.search(r"MaxTargets: (\d+)",head)
        if most:out["most"]=int(most[1])
        if "SplitsDamage: true" in head:out["split"]=True
        return out
    if chain<2:return None
    keep=float(re.search(r"ChainAmp: ([\d.]+)",one)[1])
    out={"most":chain}
    if keep!=1:out["keep"]=keep
    if spell in returning:out["back"]=True
    return out
thrown=set()
for p in Path("DeltaSim").glob("*.lua"):
    for m in re.finditer(r"\{[^{}]*\bkind\s*=\s*\"damage\"[^{}]*\}",p.read_text(encoding="utf-8")):thrown.add(int(re.search(r"\bspell\s*=\s*(\d+)",m[0])[1]))
thrown|={i.onUse.spell for i in g.DeltaSimItems["items"].values() if i.onUse and i.onUse.pulses}
ours={k:dict(v.items()) for k,v in g.DeltaSimEngine.reach.items()}
wrong=["%d %s: %s, the reference says %s"%(k,re.search(r'Name: "([^"]*)"',heads[k])[1],ours.get(k),reach(k)) for k in sorted(thrown|set(ours)) if ours.get(k)!=reach(k)]
assert not wrong,"\n"+"\n".join(wrong)
print("Effects that reach several enemies: %d of %d, each as many as in the reference OK"%(len(ours),len(thrown|set(ours))))
# The auras that a player carries (tools/auras.py): the file says what the reference says today.
sys.path.insert(0,"tools")
import auras,eol
written,count=auras.text()
assert eol.read("DeltaSim/Auras.lua")==written,"python tools/auras.py"
print("Auras of a player: %s, as the reference has them OK"%count)
# Nothing left unsaid: a piece or an enchant to which the reference gives a rule is counted, or its page says that it is not.
import modules
ruled,ruledEnch=set(),set()
for f in Path(".ref/forever/sim").rglob("*.go"):
    if f.name.endswith("_test.go") or "spelldata" in f.parts:continue
    for a,b,c_,e,f_ in re.findall(r"NewItemEffect\((\d+)|\bItemID:\s*(\d+)|ForItem\((\d+)\)|NewEnchantEffect\((\d+)|EnchantID:\s*(\d+)",f.read_text(encoding="utf-8")):
        if a or b or c_:ruled.add(int(a or b or c_))
        if e or f_:ruledEnch.add(int(e or f_))
# Threat and herbs change no fight. The spell damage of these leggings serves nobody who casts nothing.
QUIET={2613,2621,8695};NOSPELL={"ROGUE","WARRIOR","DRUID.cat"}
for token in ("ROGUE","HUNTER","PALADIN","WARRIOR","MAGE","PRIEST","WARLOCK","SHAMAN","DRUID","SHAMAN.enhancement","DRUID.cat","PRIEST.smite"):
    vm=modules.load(token);v=vm.globals();v.ids,v.eids=vm.table_from(sorted(ruled)),vm.table_from(sorted(ruledEnch))
    silent=vm.execute('''
local db,M,E,I,X=DeltaSimCatalog,DeltaSimProfiles,DeltaSimEffectInfo,DeltaSimItems,DeltaSimCasters
local D,out=DeltaSimClasses.active.combat or {},{}
for k=1,#ids do
 local id=ids[k];local i,fits=db.items[id],false
 if i then for _,s in ipairs(M.slots) do fits=fits or M.fits(i,s) end end
 if fits and not (i.special or i.effects or i.set or i.mobs or i.area or i.areas or i.skills or i.petBonus or I.items[id] or X and (X.procs[id] or X.uses[id] or X.low[id] or X.idle[id])
  or D.read and D.read[id] or E.tips[id] or E.out[id] or E.missing[id]) then out[#out+1]=id end
end
for k=1,#eids do
 local id=eids[k];local e=M.enchants(id)[1]
 if e and not (e.proc or e.mobs or e.flat or next(e.stats or {}) or E.enchTips[id] or E.enchOut[id] or I.enchants and I.enchants[id] or X and X.enchants[id]) then out[#out+1]=id end
end
return table.concat(out,",")''')
    used={k:i.onUse for k,i in v.DeltaSimItems["items"].items() if i.onUse and i.onUse.spell in heads}
    wrong=[k for k,u in used.items() if bool(u.restarts)!=restarts(heads[u.spell].split("\n")[0])]
    assert not wrong,(token,"starts the swings again, or not",wrong)
    silent={int(n) for n in silent.split(",") if n}-QUIET-({278970} if token in NOSPELL else set())
    assert not silent,(token,"has a rule and nobody says it",sorted(silent))
print("Rules of the reference: %d pieces and %d enchants, each counted or told for the eleven engines, and what starts the swings again OK"%(len(ruled),len(ruledEnch)))
# What a tank wears: every step of every set that he can reach is played, said, or worth nothing to him, and the addon has what is written.
import tank_effects
from modules import load
steps=tank_effects.sets(d)
v=load("WARRIOR.tank").globals()
F=v.DeltaSimFoe
assert {i:{n:dict(x.items()) for n,x in t.items()} for i,t in F.sets.items()}==steps
assert {i:list(t.values()) for i,t in F.setUnread.items()}==tank_effects.SET_UNREAD
missing=[(i,n) for i,t in tank_effects.SET_UNREAD.items() for n in t if "unread.%d.%d"%(i,n) not in v.DeltaSim.texts]
assert not missing,missing
print("Sets of a tank: each step played, said, or worth nothing to him OK")
