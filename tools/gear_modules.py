"""Build the standalone class equipment modules from the pinned WoWSims revision."""
import json,re,subprocess
from pathlib import Path
from source_rows import db,where,lua,recipe_costs
import areas
root=Path(__file__).resolve().parents[1]
repo=root/'.ref/forever'
revision=(root/'DeltaSim/Catalog.lua').read_text(encoding="utf8").split()[4]
assert revision==subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()
classes={
 'Hunter':dict(name='Chasseur',slot='Distance',spec='hunter/dps',id=3,armor=3,dual=True,
    weapons=[1,2,3,6,8,9],ranged=[1,2,3],color='AAD974',reference='1 EP = 1 point d’agilité',
    profiles=[('Turret','Distance','Tirs à distance',19434),('Weave','Hybride','Tirs et mêlée',2643),('Melee','Mêlée','Corps à corps',2973)]),
 'Paladin':dict(name='Paladin',slot='Libram',spec='paladin/retribution',id=2,armor=4,dual=False,
    weapons=[1,4,5,6,7,9],ranged=[7],color='F7A1CA',reference='1 EP = 1 point de puissance d’attaque',
    profiles=[('UnsealedWrath','Vindicte','Unsealed Wrath',20271),('HolyShock','Horion','Holy Shock',20473)])
}
stats={0:'str',1:'agi',2:'sta',3:'int',5:'sp',9:'holy',12:'pierce',13:'spi',14:'ap',15:'rap',17:'hr',18:'cr',19:'haste',20:'arp',21:'er',31:'mp5'}
pseudo={9:'holyHit',12:'hit',13:'sh',14:'crit',15:'sc',20:'speed',21:'rspeed',24:'rhit',25:'rcrit',27:'exp'}
names=dict(Strength='str',Agility='agi',Intellect='int',SpellDamage='sp',HolyDamage='holy',SpellPiercing='pierce',
    Spirit='spi',AttackPower='ap',RangedAttackPower='rap',HitRating='hr',CritRating='cr',HasteRating='haste',
    ArmorPenetration='arp',ExpertiseRating='er',MP5='mp5',MainHandDps='mh',OffHandDps='oh',RangedDps='bow',
    SchoolHitPercentHoly='holyHit',RangedHitPercent='rhit')
weapons={1:'Axe',2:'Dagger',3:'Fist',4:'Mace',5:'OffHand',6:'Polearm',7:'Shield',8:'Staff',9:'Sword'}
def table(**fields):
    return '{'+','.join(k+'='+lua(v) for k,v in fields.items() if v is not None and v is not False)+ '}'
def extract(fields,values):
    return {fields[int(k)]:v for k,v in (values.items() if isinstance(values,dict) else enumerate(values)) if v and int(k) in fields}
def permanent(unit):
    return extract(stats,unit.get('stats',{}))|extract(pseudo,unit.get('pseudoStats',{}))
def profiles(c):
    content=subprocess.check_output(['git','-C',str(repo),'show',revision+':ui/specs/'+c['spec']+'/presets.ts'],encoding='utf8')
    result=[]
    for key,label,description,spell in c['profiles']:
        section=content.split('export const '+key+'EpWeights =',1)[1].split('\n);',1)[0]
        rows=re.findall(r'\[(?:Pseudo)?Stat\.(?:Pseudo)?Stat(\w+)\]:\s*(.*?),',section)
        assert len(rows)==section.count('[Stat.')+section.count('[PseudoStat.') and len(rows)>=8
        values={}
        for name,value in rows:
            split=value.split(' * ')
            assert split[1:] in ([],['Mechanics.HIT_RATING_PER_HIT_PERCENT'])
            values[names[name]]=round(float(split[0])*(10 if len(split)==2 else 1),8)
        result.append(dict(key=key,name=label,description=description,spell=spell,weights=values))
    return result
def eligible(i,c):
    if i.get('classAllowlist') and c['id'] not in i['classAllowlist']:return False
    if not 1<=i.get('type',0)<=14 or i.get('reqLvl',0)>60 or i.get('armorType',0)>c['armor']:return False
    if i['type']==13:
        if i.get('weaponType') not in c['weapons'] or i.get('handType') not in (1,2,3,4):return False
        if not c['dual'] and i['handType']==3 and i['weaponType'] not in (5,7):return False
    if i['type']==14:return i.get('rangedWeaponType') in c['ranged']
    return True
def hunter_pets():
    # Keep only abilities used for single-target damage and resource decisions.
    names={'Bat':'Chauve-souris','Bear':'Ours','BirdOfPrey':'Oiseau de proie','Boar':'Sanglier','CarrionBird':'Charognard',
           'Cat':'Félin','CoreHound':'Chien du Magma','Crab':'Crabe','Crocilisk':'Crocilisque','Fox':'Renard',
           'Gorilla':'Gorille','Hyena':'Hyène','Raptor':'Raptor','Scorpid':'Scorpide','Spider':'Araignée',
           'Tallstrider':'Haut-trotteur','Turtle':'Tortue','WindSerpent':'Serpent des vents','Wolf':'Loup'}
    sim=repo/'sim'
    pets=(sim/'hunter/pet_families_auto_gen.go').read_text(encoding="utf-8")
    ranks=(sim/'hunter/spell_data_auto_gen.go').read_text(encoding="utf-8")
    raw=(sim/'core/spelldata/spells_auto_gen.go').read_text(encoding="utf-8")
    spells={int(q.split(',')[0]):q for q in raw.split('\n\t{ID: ')[1:]}
    def value(row,key):
        match=re.search(r'\b'+key+r': (-?[0-9]+)',row)
        return int(match[1]) if match else 0
    families={};skills={}
    for fam,passive,x in re.findall(r'"(\w+)":.*?Ranked\((\d+)\).*?Ladder\{(.*?)\}',pets):
        bonus=next(value(r,'BasePoints') for r in spells[int(passive)].splitlines() if 'A_MOD_DAMAGE_PERCENT_DONE' in r)
        order=[]
        for k in re.findall(r'spellData\.(\w+)Triggered',x):
            if k in ('Charge','Dive','Dash','Prowl','ShellShield'):continue
            ladder=re.search(k+r'Triggered:\s+spelldata.Ranked\((.*?)\)',ranks)
            spell=int(ladder[1].split(', ')[-1]);row=spells[spell]
            if value(row,'MaxTargets')>1:continue
            label=re.search('Name: "([^"]+)"',row)[1]
            skills[k]=dict(name=label,id=spell,cost=value(row,'Cost'),base=value(row,'BasePoints'),
                cd=max(value(row,'CategoryCooldownMs'),value(row,'CooldownMs'))/1000,dur=value(row,'DurationMs')/1000,
                period=value(row,'PeriodMs')/1000,school=value(row,'School'))
            order.append(k)
        assert order
        families[fam]=dict(name=names[fam],bonus=bonus,skills=order)
    assert set(families)==set(names)
    return ['module.families='+lua(families),'module.petSkills='+lua(skills)]

def class_data(key):
    trees=json.loads((repo/'ui/sim/talents/trees'/(key.lower()+'.json')).read_text(encoding="utf-8"))
    prereqs={}
    out=[]
    for tree in trees:
        nodes=[]
        for t in tree['talents']:
            loc=t['location']
            nodes.append(dict(key=t['fieldName'],row=loc['rowIdx'],col=loc['colIdx'],name=t['fancyName'],
                              spell=t['spellId'],max=t['maxPoints'],**{'def':t['definitionId']}))
            if t.get('prereqLocation'):
                prereqs[t['fieldName']]=next(q['fieldName'] for q in tree['talents'] if q["location"]==t["prereqLocation"])
        out.append(dict(name=tree['name'],talents=nodes))
    slots=[1,2,3,15,5,9,10,6,7,8,11,12,13,14,16,17,18]
    names={'mm':'Précision','bm':'Maîtrise des bêtes','sv':'Survie à distance','sv_melee':'Survie en mêlée',
           'sv_weave':'Survie hybride','unsealed_wrath':'Vindicte','holy_shock':'Horion sacré'}
    models=[]
    for x in json.loads((root/'tests/combat_refs.json').read_text(encoding='utf8')):
        assert x["Revision"]==revision
        if x["GearName"] not in ("pre","bis"):continue
        if bool(x['Pet'])!=(key=='Hunter') or x['Duration']!=180 or not x['Buffed']:continue
        gear=x["Gear"]["items"]
        def field(k):return {s:i[k] for s,i in zip(slots,gear) if i.get(k)}
        models.append(dict(name=names[x['Name']],code=x['Talents'],style=x['Name'],tier=x['GearName'],
                           pet=x['Pet'] or 'PetNone',gear=field('id'),ench=field('enchant')))
    return ['DeltaSimData.talentTrees='+lua(out),'DeltaSimPrereqs='+lua(prereqs),'module.builds='+lua(models)]

def build(key,c):
    meta=dict(name=c['name'],unit='EP',mode='equipment',slot=c['slot'],color=c['color'],reference=c['reference'],dual=c['dual'])
    lines=['-- Generated by tools/gear_modules.py from WoWSims Forever '+revision+' (MIT)',
        'local module=DeltaSimClasses.register("'+key.upper()+'",'+table(**meta)+')',
        'if not module then return end','module.profiles='+lua(profiles(c)),
        *class_data(key),*(hunter_pets() if key=='Hunter' else []),'local db=DeltaSimCatalog','module.sharedSets=db.sets','db.items={']
    sources,sets={},{}
    count=0
    for i in db['items']:
        if not eligible(i,c):continue
        count+=1
        a=i['scalingOptions']['0']
        row=table(name=i['name'],kind=i['type'],ilvl=a.get('ilvl'),q=i['quality'],phase=i['phase'],icon=i.get('icon'),
            stats=extract(stats,a.get('stats',{}))|extract(pseudo,i.get('pseudoStats',{})),
            wt=weapons.get(i.get('weaponType')),hand=i.get('handType'),ranged=i.get('rangedWeaponType'),speed=i.get('weaponSpeed'),
            low=a.get('weaponDamageMin'),high=a.get('weaponDamageMax'),reduced=a.get('reducedCasterWeaponDamage'),
            skills={x['skill']:x['value'] for x in a.get("weaponSkills",[])} or None,
            mobs={m:permanent(v['unitStats']) for v in a.get('mobTypeStats',[]) for m in v['mobTypes']} or None,
            areas=areas.stats(a),
            set=i.get('setId'),unique=i.get('unique'),limit=i.get('limitCategory'),quantity=i.get('limitQuantity'),
            faction=i.get('factionRestriction'),effects=bool(i.get('itemEffects') or a.get('weaponSkills') or a.get('mobTypeStats') or a.get('areaStats')),
            special=any(v.get('buffId') not in (27206,1294786,1308917,1291097) for v in i.get('itemEffects',[])),
            petBonus=any(v.get('buffId')==27206 for v in i.get('itemEffects',[])),
            suffix=i.get('randomSuffixOptions'),points=a.get('randPropPoints') if i.get('randomSuffixOptions') else None)
        lines.append('['+str(i['id'])+']='+row+',')
        if i.get('setId'):sets[i['setId']]=i['setName']
        if i.get('sources'):sources[i['id']]=where(i)
    lines+=['}','db.setNames='+lua(sets),'db.sets={}','db.enchants={']
    valid=set()
    for i in db['enchants']:
        if i.get('classAllowlist') and c['id'] not in i['classAllowlist']:continue
        if i.get('enchantType')==2 and 7 not in c['weapons'] or i.get('enchantType')==4 and 8 not in c['weapons']:continue
        if i.get('enchantType')==5 and 5 not in c['weapons']:continue
        if i['type']==14 and not {1,2,3}.intersection(c['ranged']):continue
        valid.add((i['effectId'],i['applySpellIds'][0]))
        lines.append(table(id=i['effectId'],name=i['name'],types=[i['type']]+i.get('extraTypes',[]),stats=permanent(i['unitStats']),
            apply=i['applySpellIds'][0],product=i.get('itemId') if not i['name'].startswith('Enchant ') else None,phase=i['phase'],
            flat=i.get('weaponDamage'),rule=i.get('enchantType'),proc=i.get('procKind'),icon=i.get('icon'),spell=i['spellId'])+',')
    costs,phases=recipe_costs(valid)
    lines+=['}','DeltaSimSources.costs='+lua(costs),'DeltaSimSources.phase='+lua(phases),'db.suffixes={']
    for i in db['randomSuffixes']:
        a=i['unitStats']
        lines.append('['+str(i['id'])+']='+table(name=i['name'],stats=extract(stats,a['stats']),extra=extract(pseudo,a.get('pseudoStats',[])),caster=i.get('reducedCasterDps'))+',')
    lines+=['}','DeltaSimSources.items={']+['['+str(k)+']='+lua(v)+',' for k,v in sources.items()]+['}']
    (root/'DeltaSim'/(key+'.lua')).write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
    print(key,count,'items',len(valid),'enchants',len(sources),'sources')
if __name__=='__main__':
    for key,c in classes.items():build(key,c)
