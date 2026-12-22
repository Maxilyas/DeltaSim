"""Independent checks for catalog coverage and live game identifiers used by the interface."""
from pathlib import Path
import json,re,os
from check import runtime
l=runtime()
g=l.globals()
l.execute(Path('DeltaSim/Sources.lua').read_text(encoding="utf-8"))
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
rates=0
for i in d['items']:
    if i['id'] not in loaded:continue
    k=i['id']
    assert items[k].phase==i['phase']
    assert bool(sources['items'][k])==bool(i.get('sources')),k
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
assert rates>100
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
print("WoWSims data verified",len(loaded),"items,",len(c.enchants),"enchant spells,",rates,"trigger rates,",len(list(sources.costs.keys())),"kits and scopes")
