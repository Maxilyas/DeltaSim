"""Every piece of equipment of the pinned WoWSims revision, once for the nine classes: DeltaSim/Gear.lua.

A row holds what the database says of a piece: statistics, weapon, set, suffixes, places, required level, armor.
The rows are cut by the classes that can wear them and by their use below level 60, and written as texts: the
addon compiles the texts of one class (DeltaSim/Armory.lua) and lets the others go. What a class may wear comes
from the reference (ui/sim/player/classes/capabilities_auto_gen.ts), never from a list kept here.

Needs only .ref/forever at the revision of DeltaSim/Catalog.lua. No Go step. An item whose database row has no
reqLvl is left out of the levels: the addon then asks the client."""
from pathlib import Path
import json,re,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
import areas
from eol import write
from source_rows import db,where
src=root/'.ref/forever'
def revision():
    """The commit checked out in the reference, read from its files: HEAD holds it, or names the branch that does."""
    git=src/'.git'
    head=(git/'HEAD').read_text().strip()
    if head.startswith('ref: '):
        name=head[5:]
        head=(git/name).read_text().strip() if (git/name).exists() else next(l.split()[0] for l in (git/'packed-refs').read_text().splitlines() if l.endswith(' '+name))
    assert re.fullmatch('[0-9a-f]{40}',head),head
    return head
def pinned():
    """The revision of Catalog.lua, which must be the one checked out."""
    rev=revision()
    named=(root/'DeltaSim/Catalog.lua').read_text(encoding='utf8').split()[4]
    assert rev==named,('Check out the catalog revision in .ref/forever',rev,named)
    return rev
# The class numbers of proto/common.proto, in the order of the reference.
CLASSES={'WARRIOR':1,'PALADIN':2,'HUNTER':3,'ROGUE':4,'PRIEST':5,'SHAMAN':7,'MAGE':8,'WARLOCK':9,'DRUID':11}
WEAPONS={1:'Axe',2:'Dagger',3:'Fist',4:'Mace',5:'OffHand',6:'Polearm',7:'Shield',8:'Staff',9:'Sword'}
ARMORS={'Cloth':1,'Leather':2,'Mail':3,'Plate':4}
RANGED={'Bow':1,'Crossbow':2,'Gun':3,'Thrown':4,'Wand':5,'Idol':6,'Libram':7,'Totem':8}
def capabilities():
    """{class: {armor: 1..4, weapons: {type: two hands allowed}, ranged: set, dual: bool}}, read from the reference."""
    text=(src/'ui/sim/player/classes/capabilities_auto_gen.ts').read_text(encoding='utf8')
    def section(name):
        body=re.search(r'export const '+name+r'\b.*? = \{(.*?)\n\};',text,re.S)[1]
        return dict(re.findall(r'\[Class\.Class(\w+)\]: \[(.*?)\],\n',body+'\n'))
    armor,weapons,ranged=section('CLASS_ARMOR_TYPES'),section('CLASS_WEAPON_TYPES'),section('CLASS_RANGED_WEAPON_TYPES')
    dual=set(re.findall(r'Spec\.Spec(\w+)',re.search(r'SPEC_CAN_DUAL_WIELD = .*?\[(.*?)\]\);',text,re.S)[1]))
    number={v:k for k,v in WEAPONS.items()}
    out={}
    for token in CLASSES:
        name=token.capitalize()
        out[token]=dict(armor=max(ARMORS[a] for a in re.findall(r'ArmorType(Cloth|Leather|Mail|Plate)',armor[name])),
            weapons={number[w]:two=='true' for w,two in re.findall(r'WeaponType\.WeaponType(\w+), canUseTwoHand: (true|false)',weapons[name])},
            ranged={RANGED[r] for r in re.findall(r'RangedWeaponType\.RangedWeaponType(\w+)',ranged[name])},
            dual=any(s.endswith(name) for s in dual))
        assert out[token]['weapons'] and out[token]['ranged'],token
    return out
ABLE=capabilities()
def wears(i,token):
    """Can this class ever put this piece on, whatever its level?"""
    c=ABLE[token]
    if i.get('classAllowlist') and CLASSES[token] not in i['classAllowlist']:return False
    if not 1<=i.get('type',0)<=14 or i.get('reqLvl',0)>60 or i.get('armorType',0)>c['armor']:return False
    if i['type']==13:
        hand,kind=i.get('handType'),i.get('weaponType')
        if kind not in c['weapons'] or hand not in (1,2,3,4) or hand==4 and not c['weapons'][kind]:return False
        # A weapon of the off hand asks for two weapons. A shield or an object does not.
        return c['dual'] or hand!=3 or kind in (5,7)
    return i['type']!=14 or i.get('rangedWeaponType') in c['ranged']
# Every number an item, a suffix or an enchant can carry, by the Stat and PseudoStat numbers of the reference. The
# armor of the piece itself (27) stands apart, what it adds to it (28, 38) joins it. Resistances go by their school.
STATS={0:'str',1:'agi',2:'sta',3:'int',4:'heal',5:'sp',6:'arcane',7:'fire',8:'frost',9:'holy',10:'nature',11:'shadow',12:'pierce',13:'spi',
       14:'ap',15:'rap',16:'feral',17:'hr',18:'cr',19:'haste',20:'arp',21:'er',22:'def',23:'block',24:'blockv',25:'dodge',26:'parry',28:'armorValue',
       29:'hp',30:'mana',31:'mp5',32:'resArcane',33:'resFire',34:'resFrost',35:'resNature',36:'resShadow',37:'phys',38:'armorValue',39:'hp5'}
PSEUDO={4:'dodgep',5:'parryp',9:'holyHit',12:'hit',13:'sh',14:'crit',15:'sc',16:'blockp',20:'speed',21:'rspeed',22:'cast',24:'rhit',25:'rcrit',27:'exp',37:'feralSkill'}
def numbers(stats,pseudo=()):
    """{name: amount} of two rows of the reference, without the zeros."""
    out={}
    for names,values in ((STATS,stats),(PSEUDO,pseudo)):
        for k,v in (values.items() if isinstance(values,dict) else enumerate(values)):
            if not v or names is STATS and int(k)==27:continue
            assert int(k) in names,(int(k),'a statistic without a name')
            out[names[int(k)]]=out.get(names[int(k)],0)+v
    return out
def lua(x):
    if isinstance(x,dict):return '{'+','.join((k if isinstance(k,str) else '[%d]'%k)+'='+lua(v) for k,v in x.items() if v is not None and v is not False)+'}'
    if isinstance(x,(list,tuple)):return '{'+','.join(map(lua,x))+'}'
    if isinstance(x,bool):return 'true' if x else 'false'
    if isinstance(x,float) and x==int(x):x=int(x)
    return json.dumps(x,ensure_ascii=False)
# Honor gear of the newest vendors has no other mark of its side than the rank in its name.
RANKS={1:('Grand Marshal','Field Marshal','Marshal','Lieutenant Commander','Knight-Champion','Knight-Captain','Knight-Lieutenant','Sergeant Major','Master Sergeant','Highlander','Sentinel'),
    2:('High Warlord','Warlord','General','Champion','Centurion','Legionnaire','Blood Guard','First Sergeant','Senior Sergeant','Outrider','Defiler','Scout')}
def side(i):
    """1 for the Alliance, 2 for the Horde, None when both sides can get it. A piece that binds when picked up belongs to the
    side of every vendor and quest that gives it. The sets of the Paladin and of the Shaman are left alone: their quests date
    from when each class belonged to one side, and both have the two today."""
    if i.get('factionRestriction') or i.get('bindType')!=1:return i.get('factionRestriction')
    if i.get('classAllowlist') and set(i['classAllowlist'])<={2,7}:return None
    seen=set()
    for source in i.get('sources',[]):
        for kind,a in source.items():
            if kind!='pvp':seen.add(a.get('faction') or 0)
    if seen:return seen.pop() if len(seen)==1 and seen<={1,2} else None
    if not i.get('sources'):return None
    name=i['name'].removeprefix('Premier ')
    for number,ranks in RANKS.items():
        if any(name.startswith(rank+"'s ") for rank in ranks):return number
def row(i,early):
    a=i['scalingOptions']['0']
    effects=i.get('itemEffects',[])
    kinds={}
    for v in a.get('mobTypeStats',[]):
        for m in v['mobTypes']:
            assert m not in kinds,(i['id'],'two bonuses against one kind of creature')
            kinds[m]=numbers(v['unitStats'].get('stats',[]),v['unitStats'].get('pseudoStats',[]))
    out=dict(name=i['name'],kind=i['type'],ilvl=a.get('ilvl'),q=i['quality'],phase=i['phase'],icon=i.get('icon'),
        stats=numbers(a.get('stats',{}),i.get('pseudoStats',{})),
        wt=WEAPONS.get(i.get('weaponType')),hand=i.get('handType'),ranged=i.get('rangedWeaponType'),speed=i.get('weaponSpeed'),
        low=a.get('weaponDamageMin'),high=a.get('weaponDamageMax'),reduced=a.get('reducedCasterWeaponDamage'),
        unique=i.get('unique'),limit=i.get('limitCategory'),quantity=i.get('limitQuantity'),faction=side(i))
    stated=not any('Stealth' not in v.get('buffName','') for v in effects)
    known=bool(effects or a.get('weaponSkills') or a.get('mobTypeStats') or a.get('areaStats'))
    if early:return out|dict(leveling=True,effects=known)
    return out|dict(set=i.get('setId'),skills={x['skill']:x['value'] for x in a.get('weaponSkills',[])} or None,mobs=kinds or None,areas=areas.stats(a),
        effects=known,stated=known and stated,
        special=any(v.get('buffId') not in (27206,1294786,1308917,1291097) for v in effects),
        petBonus=any(v.get('buffId')==27206 for v in effects))
def enchants():
    """One row for each enchant and the classes that can use it: the shield, the staff, the object of the off hand, the
    scope and the two-handed weapon it goes on must be theirs."""
    rows=[]
    for e in db['enchants']:
        rule=e.get('enchantType')
        need={2:7,4:8,5:5}.get(rule)
        # One of them is only known as two-handed by its name.
        two=rule==1 or 'Enchant 2H Weapon' in e['name']
        def fits(t):
            c=ABLE[t]
            return not (e.get('classAllowlist') and CLASSES[t] not in e['classAllowlist'] or need and need not in c['weapons']
                or two and not any(c['weapons'].values()) or e['type']==14 and not c['ranged']&{1,2,3})
        who=[t for t in CLASSES if fits(t)]
        assert len(e['applySpellIds'])==1 and who,e['name']
        rows.append((' '.join(who),dict(id=e['effectId'],name=e['name'],types=[e['type']]+e.get('extraTypes',[]),stats=numbers(e['unitStats'].get('stats',[]),e['unitStats'].get('pseudoStats',[])),apply=e['applySpellIds'][0],
            product=e.get('itemId') if not e['name'].startswith('Enchant ') else None,phase=e['phase'],flat=e.get('weaponDamage'),rule=rule,
            proc=e.get('procKind'),icon=e.get('icon'),spell=e['spellId'])))
    return rows
def creatures():
    """Health and armor of a creature of each level, written by the reference's base_stats_parser.py."""
    source=(src/'sim/core/base_stats_auto_gen.go').read_text(encoding='utf8')
    out={int(level):(float(health),float(armor)) for level,health,armor in
         re.findall(r'^\t(\d+):\s*\{Health: ([\d.]+), Armor: ([\d.]+),',source,re.M)}
    assert sorted(out)==list(range(1,64)) and out[63][1]==3731,sorted(out)[-3:]
    return out
# The former generator took the number of a random suffix for an item and left this ring out for the three classes it
# wrote. Their catalogue stays the one they had (docs/CLASSES.md); the six others have it.
FORGOTTEN={12947:('ROGUE','HUNTER','PALADIN')}
def build():
    rev=pinned()
    leftover=json.loads((src/'assets/database/leftover_db.json').read_text(encoding='utf8'))['items']
    assert not {i['id'] for i in db['items']}&{i['id'] for i in leftover}
    suffixes,places,parts,count={},{},{},{}
    for early,items in ((False,db['items']),(True,leftover)):
        for i in items:
            who=tuple(t for t in CLASSES if wears(i,t) and t not in FORGOTTEN.get(i['id'],()))
            if not who:continue
            k,a=i['id'],i['scalingOptions']['0']
            r=row(i,early)
            text='i[%d]='%k+lua(r)
            if i.get('randomSuffixOptions'):
                # The same few lists of suffixes come back on hundreds of items.
                n=suffixes.setdefault(tuple(i['randomSuffixOptions']),len(suffixes)+1)
                text=text[:-1]+',suffix=s[%d],points=%d}'%(n,a['randPropPoints'])
            if i.get('reqLvl',0)>0:text+='l[%d]=%d '%(k,i['reqLvl'])
            # Mail is 3 and plate 4. Cloth and leather need no entry.
            if i.get('armorType',0) in (3,4):text+='h[%d]=%d '%(k,i['armorType'])
            printed=round(a.get('stats',{}).get('27',0))
            if printed>0:text+='a[%d]=%d '%(k,printed)
            sources=where(i)[:4] if early else where(i)
            if sources:text+='w[%d]={%s}'%(k,','.join('p[%d]'%places.setdefault(q,len(places)+1) for q in sources))
            parts.setdefault((who,early),[]).append(text.rstrip())
            for t in who:count[t,early]=count.get((t,early),0)+1
    lines=['-- Generated from wowsims/forever '+rev+' (MIT), tools/gear.py',
        '-- Every piece of equipment of the reference, once. Each text holds the pieces of a group of classes, as assignments',
        '-- to the tables of Armory.lua: i the pieces, l their level, h mail (3) or plate (4), a their armor, w their sources.',
        'DeltaSimGear={',
        'suffixes={']+[lua(list(v))+',' for v in suffixes]+['},','places={']+[lua(list(v))+',' for v in places]+['},','parts={']
    for (who,early),rows in sorted(parts.items(),key=lambda x:(x[0][1],-len(x[1]),x[0][0])):
        body='\n'.join(rows)
        assert ']==]' not in body
        lines.append('{"%s",%s[==[\n%s\n]==]},'%(' '.join(who),'early=true,' if early else '',body))
    lines+=['},','-- Enchants, in the order of the reference. The first text names the classes.','enchants={']
    lines+=['{"%s",%s},'%(who,lua(r)) for who,r in enchants()]
    lines+=['},','-- Random suffixes: amounts for ten thousand points of the piece, then what does not depend on it.','random={']
    for e in db['randomSuffixes']:
        lines.append('[%d]='%e['id']+lua(dict(name=e['name'],stats=numbers(e['unitStats']['stats']),extra=numbers([],e['unitStats'].get('pseudoStats',[])),caster=e.get('reducedCasterDps')))+',')
    # The number of pieces at which a set gives something, from its tooltip in the reference.
    bonuses=json.loads((src/'assets/database/tooltips.json').read_text(encoding='utf8'))['sets']
    names={i['setId']:i['setName'] for i in db['items'] if i.get('setId')}
    lines+=['},','-- Sets: their name, then the numbers of pieces that give something.','sets={']
    lines+=['[%d]={%s,%s},'%(k,lua(v),lua(sorted({n for n,_ in bonuses[str(k)]['b']}))) for k,v in sorted(names.items())]
    lines+=['}}','-- Health and armor of a creature of each level (CreatureStatsByLevel).','DeltaSimCreatures={']
    lines+=['[%d]={health=%d,armor=%d},'%(k,*v) for k,v in sorted(creatures().items())]+['}']
    write(root/'DeltaSim/Gear.lua','\n'.join(lines)+'\n',crlf=False)
    print('Gear.lua',sum(map(len,parts.values())),'pieces in',len(parts),'texts,',len(places),'sources,',len(suffixes),'lists of suffixes')
    for t in CLASSES:print('  %-8s %d pieces, %d more below level 60'%(t,count[t,False],count[t,True]))
if __name__=='__main__':build()
