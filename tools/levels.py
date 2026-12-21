"""Write what the pinned WoWSims revision says about levels and leveling gear.

DeltaSim/Levels.lua: required level, mail or plate, armor value, creature health and armor by level.
DeltaSim/Leveling.lua: the equipment of leftover_db.json that the class catalogs do not list (starting
gear, vendor whites, random greens). The addon reads it below level 60 only.

Needs only .ref/forever at the revision of DeltaSim/Catalog.lua. No Go step. An item whose
database row has no reqLvl is left out of the levels: the addon then asks the client."""
from pathlib import Path
import json,re,subprocess,sys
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
sys.path.insert(0,str(root/'tools'))
from gear_modules import classes,eligible,weapons,extract,pseudo
from source_rows import src as source_row
def rogue(i):
    # Same rule as fits() in tools/generate.py.
    if i.get('classAllowlist') and 4 not in i['classAllowlist']:return False
    if not i.get('type') or i.get('reqLvl',0)>60 or i.get('armorType',0)>2:return False
    if i['type']==13:return i.get('weaponType') in (1,2,3,4,5,9) and i.get('handType') in (1,2,3)
    if i['type']==14:return i.get('rangedWeaponType') in (1,2,3,4)
    return True
leftover=json.loads((src/'assets/database/leftover_db.json').read_text(encoding='utf8'))['items']
extra={}
for i in leftover:
    # One bit per class module, in the order of DeltaSim/Facts.lua.
    mask=rogue(i)+2*eligible(i,classes['Hunter'])+4*eligible(i,classes['Paladin'])
    if mask and i['id'] not in listed:extra[i['id']]=(i,mask)
everything=db['items']+[i for i,_ in extra.values()]
listed|=set(extra)
required={i['id']:i['reqLvl'] for i in everything if i['id'] in listed and i.get('reqLvl',0)>0}
assert len(required)>5000 and max(required.values())<=60,(len(required),max(required.values()))
# proto ArmorType: 3 is mail and 4 is plate. Cloth and leather need no entry.
heavy={i['id']:i['armorType'] for i in everything if i['id'] in listed and i.get('armorType',0) in (3,4)}
# Stat 27 is the armor printed on the item. Bonus armor stays out, as in the catalogs.
armor={i['id']:round(i['scalingOptions']['0'].get('stats',{}).get('27',0)) for i in everything if i['id'] in listed}
armor={k:v for k,v in armor.items() if v>0}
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
      '-- Armor printed on each item that has some.\n'
      'DeltaSimArmor = {\n'+table(armor)+'\n}\n'
      '-- Health and armor of a creature of each level (CreatureStatsByLevel).\n'
      'DeltaSimCreatures = {\n'+'\n'.join('[%d]={health=%d,armor=%d},'%(k,*creatures[k]) for k in sorted(creatures))+'\n}\n')
(dest/'Levels.lua').write_bytes(text.replace('\n','\r\n').encode('utf8'))
missing=len(listed)-len(required)
print('Levels.lua',len(required),'required levels,',missing,'catalog items without one,',len(heavy),'mail or plate items,',len(creatures),'creature levels') 
# Union of the numbers kept by tools/generate.py and tools/gear_modules.py. Facts.lua keeps those of the class.
stats={0:'str',1:'agi',2:'sta',3:'int',5:'sp',7:'fire',9:'holy',10:'nature',12:'pierce',13:'spi',14:'ap',15:'rap',
       17:'hr',18:'cr',19:'haste',20:'arp',21:'er',29:'hp',31:'mp5',37:'phys'}
def lua(x):
    if isinstance(x,dict):return '{'+','.join((k if isinstance(k,str) else '[%d]'%k)+'='+lua(v) for k,v in x.items())+'}'
    if isinstance(x,(list,tuple)):return '{'+','.join(map(lua,x))+'}'
    if isinstance(x,bool):return 'true' if x else 'false'
    if isinstance(x,float) and x==int(x):x=int(x)
    return json.dumps(x,ensure_ascii=False)
rows=[]
shared={}
for k in sorted(extra):
    i,mask=extra[k];a=i['scalingOptions']['0']
    row=dict(name=i['name'],kind=i['type'],ilvl=a.get('ilvl'),q=i['quality'],phase=i['phase'],icon=i.get('icon'),
        stats=extract(stats,a.get('stats',{}))|extract(pseudo,i.get('pseudoStats',{})),
        wt=weapons.get(i.get('weaponType')),hand=i.get('handType'),ranged=i.get('rangedWeaponType'),speed=i.get('weaponSpeed'),
        low=a.get('weaponDamageMin'),high=a.get('weaponDamageMax'),reduced=a.get('reducedCasterWeaponDamage'),
        unique=i.get('unique'),limit=i.get('limitCategory'),quantity=i.get('limitQuantity'),faction=i.get('factionRestriction'),
        suffix=i.get('randomSuffixOptions'),points=a.get('randPropPoints') if i.get('randomSuffixOptions') else None,
        class_=mask,src=list(dict.fromkeys(tuple(source_row(x)) for x in i.get('sources',[])))[:4] or None)
    text='[%d]='%k+lua({('for_' if f=='class_' else f):v for f,v in row.items() if v not in (None,False)})+','
    if row['suffix']:
        # The same few suffix lists come back on hundreds of items.
        n=shared.setdefault(tuple(row['suffix']),len(shared)+1)
        text=text.replace('suffix='+lua(row['suffix']),'suffix=s[%d]'%n)
    rows.append(text)
assert 3000<len(rows)<4000 and not set(extra)&{i['id'] for i in db['items']},len(rows)
text=('-- Generated from wowsims/forever '+rev+' (MIT), tools/levels.py\n'
      '-- Leveling equipment outside the class catalogs. for_ adds 1 for the Rogue, 2 for the Hunter, 4 for the Paladin.\n'
      'local s={\n'+'\n'.join(lua(v)+',' for v in shared)+'\n}\n'
      'DeltaSimLeveling = {\n'+'\n'.join(rows)+'\n}\n')
(dest/'Leveling.lua').write_bytes(text.replace('\n','\r\n').encode('utf8'))
print('Leveling.lua',len(rows),'items, by class',[sum(1 for _,m in extra.values() if m&b) for b in (1,2,4)],
      ', suffixes unknown to the catalogs',sorted({x for i,_ in extra.values() for x in i.get('randomSuffixOptions',[])}-{x['id'] for x in db['randomSuffixes']}))
