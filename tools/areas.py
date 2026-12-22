"""Area bonuses ("biomes") of the pinned WoWSims revision, and DeltaSim/Areas.lua.

A fight is in any number of areas: its terrain, then the time of day, the season and the water
(sim/core/target.go encounterAreaTypes). Two rules, whatever the item:
  - the stats an item states for an area add to its printed stats, once per area entry the fight is
    in (sim/core/database.go areaStats);
  - a factor counts once, however many of its areas the fight is in (sim/core/area.go Factor).
stats() feeds the `areas` field of the catalog rows, next to `mobs`. Everything else that names an
area goes to Areas.lua by item id, set or zone. Areas named only by Go code are read from that code:
an unknown shape stops the generation instead of dropping the bonus."""
import json,re,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
src=root/'.ref/forever'
proto=(src/'proto/common.proto').read_text(encoding='utf8')
names={int(n):k for k,n in re.findall(r'AreaType(\w+) = (\d+);',re.search(r'enum AreaType \{(.*?)\}',proto,re.S)[1])}
number={v:k for k,v in names.items()}
# One table for the three classes: an engine ignores the keys it does not read. Healing (4) always
# comes with spell damage (5), and the five resistances always move together.
keys={0:'str',1:'agi',2:'sta',3:'int',5:'sp',7:'fire',9:'holy',10:'nature',12:'pierce',13:'spi',14:'ap',15:'rap',
      17:'hr',18:'cr',19:'haste',20:'arp',21:'er',23:'block',29:'hp',31:'mp5',32:'res',37:'phys'}
pseudo={9:'holyHit',12:'hit',13:'sh',14:'crit',15:'sc',20:'speed',21:'rspeed',24:'rhit',25:'rcrit',27:'exp'}
def stats(option):
    """{area: {stat: amount}} of an item's scalingOptions row, or None."""
    out={}
    for entry in option.get('areaStats',[]):
        assert set(entry)=={'areaType','unitStats'} and set(entry['unitStats'])<={'stats','pseudoStats'},entry
        a=dict(enumerate(entry['unitStats'].get('stats',[])));p=dict(enumerate(entry['unitStats'].get('pseudoStats',[])))
        a={k:v for k,v in a.items() if v};p={k:v for k,v in p.items() if v}
        same={a.pop(k) for k in range(33,37) if k in a}
        assert not same or same=={a[32]},entry
        if 4 in a:
            assert a[5]>0;a.pop(4)
        assert set(a)<=set(keys) and set(p)<=set(pseudo) and (a or p),(entry,'stat without a name')
        row=out.setdefault(entry['areaType'],{})
        for k,v in [(keys[k],v) for k,v in a.items()]+[(pseudo[k],v) for k,v in p.items()]:row[k]=row.get(k,0)+v
    return out or None
def load():
    text=(src/'sim/core/spelldata/spells_auto_gen.go').read_text(encoding='utf8')
    return {int(k):v for k,v in re.findall(r'^\t\{ID: (\d+), Name: (.*?)(?=^\t\{ID: |\Z)',text,re.M|re.S)}
def field(row,key):
    m=re.search(r'\b'+key+r': (-?[\d.]+)',row)
    return float(m[1]) if m else 0
def bonus(row):
    """The tooltip factors of tools/database/overrides AreaBonuses, baked on the spell row."""
    m=re.search(r'AreaBonusTypes: \[\]int32\{([\d, ]+)\}, AreaMultiplier: ([\d.]+), AreaDurationMultiplier: ([\d.]+)',row)
    if not m:return None
    rule=dict(areas=[int(n) for n in m[1].split(',')])
    if float(m[2])!=1:rule['amount']=float(m[2])
    if float(m[3])!=1:rule['dur']=float(m[3])
    assert len(rule)>1,row[:80]
    return rule
def listed(text):return [number[n] for n in re.findall(r'AreaType_AreaType(\w+)',text)]
def rules(db,spells):
    """Item rules by id and set rules by (set, pieces)."""
    group={int(g):number[n] for g,n in re.findall(r'^\t(\d+): +proto\.AreaType_AreaType(\w+),',(src/'sim/core/spelldata/area.go').read_text(encoding='utf8'),re.M)}
    assert len(group)==10
    items,sets,used,seen={},{},0,set()
    def put(where,key,rule):
        assert key not in where or where[key]==rule,(key,where.get(key),rule)
        where[key]=rule
    for i in db['items']:
        for e in i.get('itemEffects',[]):
            row=spells.get(e.get('buffId'),'')
            rule=bonus(row)
            if rule:put(items,i['id'],rule);seen.add(e['buffId'])
            required=int(field(row.split('Effects:')[0],'RequiredAreas'))
            # Any other group is a single zone, which WoWSims simulates nowhere (Staff of Westfall).
            if required in group:put(items,i['id'],dict(areas=[group[required]],only=True))
        rate=i.get('procRate',{})
        if rate.get('factorAreas'):put(items,i['id'],dict(areas=rate['factorAreas'],rate=float(rate['factor'])))
    code={p.name:p.read_text(encoding='utf8') for p in sorted((src/'sim/common').rglob('*.go')) if not p.name.endswith('_test.go')}
    whole='\n'.join(code.values())
    # Effects written by hand. Each branch counts the area names it read.
    kinds=dict(HitsNeeded='hits',ProcChance='rate')
    for item,kind,areas,factor in re.findall(r'RegisterArea\(core\.ActionID\{ItemID: (\d+)\}, proto\.VersusEffectKind_VersusEffectKind(\w+),\s*'
            r'core\.AreaBonus\{AreaTargets: core\.AreaTargets\{Areas: \[\]proto\.AreaType\{(.*?)\}\}, Multiplier: ([\d.]+)\}',whole):
        put(items,int(item),{'areas':listed(areas),kinds[kind]:float(factor)});used+=len(listed(areas))
    for item,areas in re.findall(r'halvedOutside\((\d+), (.*?)\)\}',whole):
        put(items,int(item),dict(areas=listed(areas),rate=2.0));used+=len(listed(areas))
    for item,area,body in re.findall(r'DamageProcExtras\[(\d+)\] = func\(character \*core\.Character, config \*core\.SpellConfig\) \{\n'
            r'\t\trow := spelldata\.MustFind\(\d+\)\n\t\tdamage := row\.DamageEffect\(\)\n\t\tcharacter\.RegisterAreaDamage\(core\.ActionID\{ItemID: \d+\}, proto\.AreaType_AreaType(\w+)(.*?)\n\t\}\n',whole,re.S):
        # A second spell of its own on each proc, cast only in the area.
        block=whole[whole.index('DamageProcExtras[%s] = func(character'%item):]
        spell=int(re.search(r'row := spelldata\.MustFind\((\d+)\)',block)[1])
        assert listed(body)==[number[area]] and 'fire.Cast(sim, target)' in body
        proc=next(e for i in db['items'] if i['id']==int(item) for e in i['itemEffects'] if e.get('proc'))
        line=next(l for l in spells[spell].splitlines() if 'E_SCHOOL_DAMAGE,' in l)
        base=field(line,'BasePoints');half=base*field(line,'Variance')/2
        school={2:'Holy',4:'Fire',8:'Nature',16:'Frost',32:'Shadow',64:'Arcane'}[field(spells[spell],'School')]
        put(items,int(item),dict(areas=[number[area]],extra=dict(spell=spell,label=re.match(r'"([^"]*)"',spells[spell])[1],hears='weapon',
            ppm=proc['proc']['ppm'],icd=proc['proc'].get('icdMs',0)/1000,kind='damage',school=school,magic=True,canCrit=True,
            min=round(base-half,3),max=round(base+half,3))));used+=2
    seasons=re.search(r'var bulwarkSeasons = .*?\{\n(.*?)\n\}\n',whole,re.S)[1]
    put(items,int(re.search(r'RegisterAreaDamage\(core\.ActionID\{ItemID: (\d+)\}, entry\.season',whole)[1]),dict(areas=listed(seasons),school=True));used+=4
    spell={k:int(v) for k,v in re.findall(r'(\w+)\s+= spelldata\.MustFind\((\d+)\)',whole)}
    def body(name):
        found=re.search(r'\nfunc '+name+r'\(.*?\n\}\n',whole,re.S)
        return found[0] if found else ''
    def setbonus(sid,pieces,text):
        # Several spells can make one bonus. Only one of them names an area.
        for n in re.findall(r'\d{4,}',text):
            rule=bonus(spells.get(int(n),''))
            if rule:put(sets,(sid,pieces),rule);seen.add(int(n));return 0
        inner=body(text) if re.fullmatch(r'\w+',text) else ''
        m=re.search(r'secondEffectInArea\(character, \w+, (\w+), proto\.AreaType_AreaType(\w+)\)',inner)
        if m:
            points=[field(l,'BasePoints') for l in spells[spell[m[1]]].splitlines() if 'SpellID:' in l]
            put(sets,(sid,pieces),dict(areas=[number[m[2]]],amount=points[1]/points[0]));return 1
        m=re.search(r'(\w+)\.AreaBonus\(\)',inner)
        if m:put(sets,(sid,pieces),bonus(spells[spell[m[1]]]));seen.add(spell[m[1]]);return 0
        if 'RegisterAreaAmount(' in inner:
            m=re.search(r':= (\w+)\.EffectN\(2\)\.BasePoints',inner)
            points=[field(l,'BasePoints') for l in spells[spell[m[1]]].splitlines() if 'SpellID:' in l]
            put(sets,(sid,pieces),dict(areas=listed(inner),amount=points[1]/points[0]));return len(listed(inner))
        assert 'AreaType' not in inner and 'AreaBonus' not in inner,(sid,pieces,text)
        return 0
    for sid,text in re.findall(r'core\.NewItemSet\(core\.ItemSet\{\s*ID: +(\d+),(.*?)\n\}\)',whole,re.S):
        for pieces,value in re.findall(r'^\t\t(\d): +(.*?),?(?: *//.*)?$',text,re.M):used+=setbonus(int(sid),int(pieces),value)
    for sid,text in re.findall(r'NewParsedItemSet\((\d+), (.*?)\n\t\}\)',whole,re.S):
        for pieces,value in re.findall(r'^\t\t(\d): \{([\d, ]+)\}',text,re.M):used+=setbonus(int(sid),int(pieces),value)
    assert used==len(listed(whole)),('An area in sim/common is not read by tools/areas.py',used,len(listed(whole)))
    # Every factor is reached from an item or a set, but for the three equip effects that the database
    # already turns into areaStats: Moonwoven, Dawnbloom and Stillwater Striders.
    assert {k for k,v in spells.items() if bonus(v)}==seen|{1306158,1308023,1308816},sorted(seen)
    # The database lists the areas an item names. Two items have an effect that WoWSims does not simulate.
    linked=[]
    for i in db['items']:
        k=i['id']
        found=set(stats(i['scalingOptions']['0']) or {})|set(items.get(k,{}).get('areas',[]))
        assert not (k in items and stats(i['scalingOptions']['0'])),k
        for (sid,_),rule in sets.items():
            if sid==i.get('setId'):found|=set(rule['areas'])
        if set(i.get('areaTypes',[]))-found:
            assert not found
            put(items,k,dict(areas=i['areaTypes'],linked=True));linked.append(k)
        else:assert found==set(i.get('areaTypes',[])) or 'extra' in items[k],(k,found,i.get('areaTypes'))
    assert linked==[277844,277910],linked
    return items,sets
def main():
    from eol import write
    rev=subprocess.check_output(['git','-C',str(src),'rev-parse','HEAD'],text=True).strip()
    pinned=(root/'DeltaSim/Catalog.lua').read_text(encoding='utf8').split()[4]
    assert rev==pinned,('Check out the catalog revision in .ref/forever',rev,pinned)
    db=json.loads((src/'assets/database/db.json').read_text(encoding='utf8'))
    spells=load()
    items,sets=rules(db,spells)
    def lua(x):
        if isinstance(x,dict):return '{'+','.join((k if isinstance(k,str) else '[%d]'%k)+'='+lua(v) for k,v in x.items())+'}'
        if isinstance(x,(list,tuple)):return '{'+','.join(map(lua,x))+'}'
        if isinstance(x,bool):return 'true' if x else 'false'
        if isinstance(x,float) and x==int(x):x=int(x)
        return json.dumps(x,ensure_ascii=False)
    zones={z['id']:z for z in db['zones']}
    npcs={n['id']:n.get('zoneId') for n in db['npcs']}
    # A preset encounter is in the zone of its first target (ui/sim/raid/encounter.ts presetChanges).
    bosses={}
    for e in db['encounters']:
        zone=npcs.get(e['targets'][0]['target']['id'])
        if zone and zones[zone].get('areaTypes'):
            for t in e['targets']:bosses[t['target']['id']]=zone
    flask=sorted({n for c in db['consumables'] for z in c.get('zoneStats',[]) for n in z['zoneIds']})
    grouped={}
    for (sid,pieces),rule in sorted(sets.items()):grouped.setdefault(sid,{})[pieces]=rule
    text=['-- Generated from wowsims/forever '+rev+' (MIT), tools/areas.py',
          '-- Areas ("biomes") are the AreaType numbers of proto/common.proto: '+', '.join('%d %s'%(k,v) for k,v in names.items() if k)+'.',
          'DeltaSimAreas={',
          '-- Every area of a zone, by AreaTable id. kind: 1 dungeon, 2 raid, 3 battleground. parent: the zone around it.',
          'zones={'+','.join('[%d]=%s'%(k,lua(sorted(z['areaTypes']))) for k,z in sorted(zones.items()) if z.get('areaTypes'))+'},',
          'kind='+lua({k:z['instanceType'] for k,z in sorted(zones.items()) if z.get('instanceType')})+',',
          'parent='+lua({k:z['parentZoneId'] for k,z in sorted(zones.items()) if z.get('parentZoneId')})+',',
          '-- The zone of each creature of a named encounter, and the zones where a flask gives more.',
          'bosses='+lua(dict(sorted(bosses.items())))+',',
          'flasks='+lua({k:True for k in flask})+',',
          '-- In any one of its areas an effect multiplies its amount, its duration (dur) or its rate, needs fewer hits,',
          '-- adds a second proc (extra), changes school, or exists only there (only). linked: not simulated by WoWSims.',
          'items={']
    text+=['[%d]=%s,'%(k,lua(items[k])) for k in sorted(items)]
    text+=['},','sets='+lua(grouped)+',','}']
    write(root/'DeltaSim/Areas.lua','\n'.join(text)+'\n')
    print('Areas.lua',len([z for z in zones.values() if z.get('areaTypes')]),'zones,',len(items),'item effects,',len(sets),'set bonuses,',len(bosses),'creatures')
if __name__=='__main__':main()
