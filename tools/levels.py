"""Write what the pinned WoWSims revision says about levels: the required level of every catalog
item, its armor type when it is mail or plate, and the creature health and armor of each level.

Needs only .ref/forever at the revision of DeltaSim/Catalog.lua. No Go step. An item whose
database row has no reqLvl is left out: the addon then asks the client."""
from pathlib import Path
import json,re,subprocess
root=Path(__file__).resolve().parents[1]
src=root/'.ref/forever'
dest=root/'DeltaSim'
rev=subprocess.check_output(['git','-C',str(src),'rev-parse','HEAD'],text=True).strip()
pinned=re.search(r'wowsims/forever (\w{40})',(dest/'Catalog.lua').read_text(encoding='utf8'))[1]
assert rev==pinned,('Check out the catalog revision in .ref/forever',rev,pinned)
db=json.loads((src/'assets/database/db.json').read_text(encoding='utf8'))
# Every item id that one of the three class modules lists.
listed=set()
for name in ('Catalog.lua','Hunter.lua','Paladin.lua'):
    listed.update(int(n) for n in re.findall(r'\[(\d+)\]=\{name="',(dest/name).read_text(encoding='utf8')))
required={i['id']:i['reqLvl'] for i in db['items'] if i['id'] in listed and i.get('reqLvl',0)>0}
assert len(required)>5000 and max(required.values())<=60,(len(required),max(required.values()))
# proto ArmorType: 3 is mail and 4 is plate. Cloth and leather need no entry.
heavy={i['id']:i['armorType'] for i in db['items'] if i['id'] in listed and i.get('armorType',0) in (3,4)}
# ExpectedStat creature values by level, written by the reference's base_stats_parser.py.
source=(src/'sim/core/base_stats_auto_gen.go').read_text(encoding='utf8')
creatures={int(level):(float(health),float(armor)) for level,health,armor in
           re.findall(r'^\t(\d+):\s*\{Health: ([\d.]+), Armor: ([\d.]+),',source,re.M)}
assert sorted(creatures)==list(range(1,64)) and creatures[63][1]==3731,sorted(creatures)[-3:]
def table(values,width=16):
    ids=sorted(values)
    return '\n'.join(','.join('[%d]=%d'%(k,values[k]) for k in ids[start:start+width])+',' for start in range(0,len(ids),width))
text=('-- Generated from wowsims/forever '+rev+' (MIT), tools/levels.py\n'
      '-- Minimum character level of each catalog item. An absent item has no level in the database.\n'
      'DeltaSimLevels = {\n'+table(required)+'\n}\n'
      '-- Catalog items made of mail (3) or plate (4).\n'
      'DeltaSimHeavyArmor = {\n'+table(heavy)+'\n}\n'
      '-- Health and armor of a creature of each level (CreatureStatsByLevel).\n'
      'DeltaSimCreatures = {\n'+'\n'.join('[%d]={health=%d,armor=%d},'%(k,*creatures[k]) for k in sorted(creatures))+'\n}\n')
(dest/'Levels.lua').write_bytes(text.replace('\n','\r\n').encode('utf8'))
missing=len(listed)-len(required)
print('Levels.lua',len(required),'required levels,',missing,'catalog items without one,',len(heavy),'mail or plate items,',len(creatures),'creature levels')
