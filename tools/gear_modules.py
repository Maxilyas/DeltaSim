"""Build the module of each class but the Rogue: talents, known builds, weights, roles, pets. The equipment, the
enchants and the suffixes are in Gear.lua (tools/gear.py), what a class may wear included.

The Hunter has an engine and one way to be played (engine="mana", ManaProfiles.lua). For the others the module says how
the class can be played (roles), which statistics count for each way (epStats of the reference) and the weights that the
reference publishes for it, if any. Some of them have an engine too: the Paladin the Hunter's, for two of his three roles,
the Warrior his own (engine="rage"), for all of his, the Mage (engine="caster", CasterProfiles.lua). The Shaman has two, the Mage's and his own.
docs/CLASSES.md says what each step asks for."""
import json,re
from pathlib import Path
from gear import ABLE,numbers,pinned
import cat_rows,striker_effects,warrior_effects
from source_rows import lua
root=Path(__file__).resolve().parents[1]
repo=root/'.ref/forever'
revision=pinned()
classes={
 'Hunter':dict(name='Chasseur',slot='Distance',spec='hunter/dps',dual=True,color='AAD974',reference='1 EP = 1 point d’agilité',
    profiles=[('Turret','Distance','Tirs à distance',19434),('Weave','Hybride','Tirs et mêlée',2643),('Melee','Mêlée','Corps à corps',2973)],
    # The raid build takes the talents of a tree from top to bottom: Summon Hawk would wait for level 32. It opens at 25, two
    # hawks that strike for eighteen seconds each, then Bestial Wrath at 40. Marksmanship after that: critical strikes, Careful Aim.
    roads=[('beastRoad',None,'deadlyAspects=5 focusedFire=2 enduranceTraining=3 unleashedFury=5 summonHawk=1 bestialSwiftness=1 ferocity=5 intimidation=1 bestialDiscipline=2 '
     'frenzy=5 bestialWrath=1 lethalAttacks=5 carefulAim=5 rapidKilling=2 efficiency=3 trueshotAura=1 mortalShots=4'),
     # The raid build, Sniper Shot still at 40: Careful Aim before the stings, and Ranged Weapon Specialization before Improved
     # Arcane Shot, which waits for the end. 1.9 % of the time from level 10 to 60, 1.3 without the water.
     ('marksmanRoad',None,'lethalAttacks=5 carefulAim=5 improvedStings=3 efficiency=2 trueshotAura=1 rapidKilling=2 mortalShots=2 rapidRecuperation=2 efficiency=5 '
      'rangedWeaponSpecialization=5 sniperShot=1 deadlyAspects=5 focusedFire=2 mortalShots=5 improvedArcaneShot=5 improvedTracking=5')])
}
names=dict(Strength='str',Agility='agi',Intellect='int',SpellDamage='sp',HolyDamage='holy',SpellPiercing='pierce',
    Spirit='spi',AttackPower='ap',RangedAttackPower='rap',HitRating='hr',CritRating='cr',HasteRating='haste',
    ArmorPenetration='arp',ExpertiseRating='er',MP5='mp5',MainHandDps='mh',OffHandDps='oh',RangedDps='bow',
    # One weapon, three numbers: its damage a second, its whole blow, and its speed, in seconds for a hand, in shots a second
    # for a bow (EquipmentPoints.lua, accumulate).
    MainHandAverageHit='mhHit',OffHandAverageHit='ohHit',RangedAverageHit='bowHit',
    MainHandWeaponSpeed='mhSpeed',OffHandWeaponSpeed='ohSpeed',RangedAttacksPerSecond='bowSpeed',
    SchoolHitPercentHoly='holyHit',RangedHitPercent='rhit')
def table(**fields):
    return '{'+','.join(k+'='+lua(v) for k,v in fields.items() if v is not None and v is not False)+ '}'
def profiles(c):
    content=(repo/'ui/specs'/c['spec']/'presets.ts').read_text(encoding='utf8')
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
        # A percentage that a set gives is worth its rating: the reference weighs the rating alone.
        for word,rating in (('hit','hr'),('crit','cr'),('speed','haste'),('exp','er')):
            if rating in values:values[word]=round(values[rating]*PER[rating],4)
        result.append(dict(key=key,name=label,description=description,spell=spell,weights=values,caps=caps('Hunter',c['spec'],values)))
    return result
def hunter_pets():
    # What changes the damage or the focus of a fight. Those that MaxTargets opens to several enemies are never used on one alone
    # (hunter/pets.go, spellConfig): several, with how many they strike when it is more than one, and half their spread.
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
            several=value(row,'MaxTargets')>1
            label=re.search('Name: "([^"]+)"',row)[1]
            hits=value(row,'ChainTargets') or several and 'Target: [2]dbcenums.ImplicitTarget{22,' in row and value(row,'MaxTargets') or 0
            spread=re.search(r'Variance: ([0-9.]+)',row)
            skills[k]=dict(name=label,id=spell,cost=value(row,'Cost'),base=value(row,'BasePoints'),
                cd=max(value(row,'CategoryCooldownMs'),value(row,'CooldownMs'))/1000,dur=value(row,'DurationMs')/1000,
                period=value(row,'PeriodMs')/1000,school=value(row,'School'),**({'several':True} if several else {}),**({'hits':hits} if hits>1 else {}),
                **({'spread':round(float(spread[1])/2,4)} if several and spread else {}))
            order.append(k)
        assert order
        families[fam]=dict(name=names[fam],bonus=bonus,skills=order)
    assert set(families)==set(names)
    return ['module.families='+lua(families),'module.petSkills='+lua(skills),*ammunition()]
# The arrow and the bullet that any shop sells, by the level that they ask for (gamertagmythras.com and rankedboost.com, WoW
# Forever, December 2026). What each one adds comes from the files of the game, through the reference.
SHOP={1:('RoughArrow','LightShot'),10:('SharpArrow','HeavyShot'),25:('RazorArrow','SolidShot'),40:('JaggedArrow','AccurateSlugs')}
def ammunition():
    text=(repo/'sim/hunter/ammo_auto_gen.go').read_text(encoding='utf-8')
    all={name:(int(id),float(dps)) for name,id,dps in re.findall(r'"(\w+)":\s*\{Name: "[^"]+", ItemID: (\d+), DPS: ([\d.]+)\}',text)}
    assert len(all)==28
    for arrow,bullet in SHOP.values():assert all[arrow][1]==all[bullet][1],(arrow,bullet)
    return ['module.ammo='+lua({id:dps for id,dps in sorted(all.values())}),'module.shop='+lua([[level,all[arrow][1]] for level,(arrow,_) in SHOP.items()])]

SLOTS=[1,2,3,15,5,9,10,6,7,8,11,12,13,14,16,17,18]
def talents(key):
    """The three trees of a class and what each talent asks for."""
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
    return ['DeltaSimData.talentTrees='+lua(out),'DeltaSimPrereqs='+lua(prereqs)]
def class_data(key):
    """The builds of the Hunter come from the fights stored with the tests."""
    names={'mm':'Précision','bm':'Maîtrise des bêtes','sv':'Survie à distance','sv_melee':'Survie en mêlée','sv_weave':'Survie hybride'}
    models=[]
    for x in json.loads((root/'tests/combat_refs.json').read_text(encoding='utf8')):
        assert x["Revision"]==revision
        if x["GearName"] not in ("pre","bis"):continue
        if bool(x['Pet'])!=(key=='Hunter') or x['Duration']!=180 or not x['Buffed']:continue
        gear=x["Gear"]["items"]
        def field(k):return {s:i[k] for s,i in zip(SLOTS,gear) if i.get(k)}
        models.append(dict(name=names[x['Name']],code=x['Talents'],style=x['Name'],tier=x['GearName'],
                           pet=x['Pet'] or 'PetNone',gear=field('id'),ench=field('enchant')))
    return [*talents(key),'module.builds='+lua(models)]
def write(key,lines):
    (root/'DeltaSim'/(key+'.lua')).write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
def build(key,c):
    meta=dict(name=c['name'],unit='EP',mode='equipment',slot=c['slot'],color=c['color'],reference=c['reference'],dual=c['dual'],engine='mana')
    write(key,['-- Generated by tools/gear_modules.py from WoWSims Forever '+revision+' (MIT)',
        'local module=DeltaSimClasses.register("'+key.upper()+'",'+table(**meta)+')',
        'if not module then return end','module.profiles='+lua(profiles(c)),
        *class_data(key),*roads(key,c),*striker_effects.lines(key.upper(),lua),*(hunter_pets() if key=='Hunter' else [])])
    print(key)
# ---- the classes without an engine
SPECS=repo/'ui/specs'
def read(path):
    """A file of the reference. The Smite Priest left it on 26 November 2026, the Warlock's SM/Ruin on 21 December: tools/kept has them.
    What it never had is ours, in tools/ours: the outfits of a Shaman who heals."""
    p=SPECS/path
    return next(q for q in (p,root/'tools/kept'/p.name,root/'tools/ours'/p.name) if q.exists()).read_text(encoding='utf8')
# The numbers of the reference in the words of Gear.lua. A role also reads the percentages that a rating gives: the
# melee ones, the spell ones, or both. The Paladin's page also weighs a point of skill with the weapon in his hand: no spec
# lists it (epPseudoStats), so no role keeps it, and a piece that adds one says that this part is not counted.
COUNT=dict(Strength=['str'],Agility=['agi'],Stamina=['sta'],Intellect=['int'],Spirit=['spi'],HealingPower=['heal'],SpellDamage=['sp'],
    ArcaneDamage=['arcane'],FireDamage=['fire'],FrostDamage=['frost'],HolyDamage=['holy'],NatureDamage=['nature'],ShadowDamage=['shadow'],SpellPiercing=['pierce'],
    AttackPower=['ap'],ArmorPenetration=['arp'],PhysicalDamage=['phys'],DefenseRating=['def'],BlockRating=['block','blockp'],BlockValue=['blockv'],
    DodgeRating=['dodge','dodgep'],ParryRating=['parry','parryp'],Armor=['armorValue'],BonusArmor=['armorValue'],ArmorNoMods=['armorValue'],Mana=['mana'],MP5=['mp5'],HP5=['hp5'],
    FeralCombatSkill=['feralSkill'],MainHandWeaponSkill=['mhSkill'],MainHandDps=['mh'],OffHandDps=['oh'],RangedHitPercent=['rhit'],SchoolHitPercentHoly=['holyHit'])
RATING=dict(HitRating=('hr',dict(melee='hit',spell='sh')),CritRating=('cr',dict(melee='crit',spell='sc')),HasteRating=('haste',dict(melee='speed',spell='cast')),ExpertiseRating=('er',dict(melee='exp')))
SCHOOLS={'arcane','fire','frost','holy','nature','shadow'}
constants=(repo/'ui/sim/constants/mechanics.ts').read_text(encoding='utf8')
PER={k:int(re.search(r'const '+n+r'_RATING_PER_\w+ = (\d+);',constants)[1]) for k,n in dict(hr='HIT',cr='CRIT',haste='HASTE',er='EXPERTISE',dodge='DODGE',parry='PARRY',block='BLOCK').items()}
def spec(path):
    """The statistics that a spec of the reference weighs (epStats), and what it is for. No piece helps one school of
    magic alone to hit: only the Paladin's weights name such a number, and keep it."""
    text=(SPECS/path/'spec.ts').read_text(encoding='utf8')
    def named(field):
        m=re.search(r'\b'+field+r':\s*\[(.*?)\]',text,re.S)
        return re.findall(r'(?:Pseudo)?Stat\.(?:Pseudo)?Stat(\w+)',m[1]) if m else []
    who,which=path.split('/')
    code=(repo/'ui/sim/player/specs'/(who+'.ts')).read_text(encoding='utf8')
    link=code[code.index("getSpecSitePath('%s', '%s')"%(who,which)):]
    flag=lambda n:re.search(r'static '+n+r' = (true|false);',link)[1]=='true'
    return named('epStats')+[n for n in named('epPseudoStats') if not n.startswith('SchoolHit') or who=='paladin'],'hold' if flag('isTankSpec') else 'heal' if flag('isHealingSpec') else 'kill'
def weights(path,marker,ways,counts,forms):
    """Published weights, rounded, for the statistics of the role alone. A rating raises the blows and the spells: when
    a role has both, a percentage of one of them is worth half of it. A weight under zero is noise around zero."""
    text=(SPECS/path).read_text(encoding='utf8')
    section=text.split('export const '+marker+' =',1)[1].split('\n);',1)[0]
    rows=re.findall(r'\[(?:Pseudo)?Stat\.(?:Pseudo)?Stat(\w+)\]:\s*(-?[\d.]+)( \* Mechanics\.HIT_RATING_PER_HIT_PERCENT)?,',section)
    assert len(rows)>=5 and len(rows)==len(re.findall(r'\[(?:Pseudo)?Stat\.',section)),(marker,len(rows))
    out={}
    for name,value,percent in rows:
        v=round(float(value)*(PER['hr'] if percent else 1),4)
        # The printed armor and what an enchant adds to it weigh the same: one number. The third only comes from spells.
        if name in ('BonusArmor','ArmorNoMods'):continue
        if name=='Health':keys=[('hp',1)]
        elif name in RATING:
            base,each=RATING[name];found=[each[w] for w in ways if w in each];keys=[(base,1)]+[(k,PER[base]/len(found)) for k in found]
        else:
            keys=[(k,1) for k in COUNT[name][:1]]
            if keys[0][0] in ('dodge','parry','block'):keys.append((keys[0][0]+'p',PER[keys[0][0]]))
        # What a weapon adds to the attack power in forms is attack power there (sim/druid/forms.go).
        if name=='AttackPower' and forms:keys.append(('feral',1))
        for k,by in keys:
            if v>0 and (k in counts or k in ('mh','oh','hp')):out[k]=round(v*by,4)
    return out
# ---- where a rating stops. The reference gives a cap or a few steps to each spec (statCaps, softCapBreakpoints): past 8% no
# blow of a skill misses a boss, past 17% no spell, past 6.5% of expertise he dodges no more. A talent or a people gives a part
# of it, that no piece has to bring.
SPELLDATA=(repo/'sim/core/spelldata/spells_auto_gen.go').read_text(encoding='utf8')
LADDERS={int(m[1]):[[int(v) for v in one.split(',')] for one in re.findall(r'\{([-\d, ]+)\}',m[2])] for m in re.finditer(r'(?m)^\t(\d+):\s+\{(\{.*\})\},$',SPELLDATA)}
# Left out: a hit that only the off hand has, and one that the enemy loses.
LAME={'furiousPrecision','insectSwarm'}
def aims(key,kind):
    """{talent: per cent at each rank} for the blows (melee, ranged) or for the spells of a class."""
    aura={'melee':'A_MOD_HIT_CHANCE','spell':'A_MOD_SPELL_HIT_CHANCE'}[kind];out={}
    for tree in json.loads((repo/'ui/sim/talents/trees'/(key.lower()+'.json')).read_text(encoding='utf-8')):
        for t in tree['talents']:
            at=SPELLDATA.find('\n\t{ID: %d, Name: '%t['spellId'])
            effects=re.findall(r'\{ID: \d+, SpellID: %d, .*'%t['spellId'],SPELLDATA[at:at+4000]) if at>=0 else []
            for j,e in enumerate(effects):
                if 'dbcenums.'+aura+',' in e and t['fieldName'] not in LAME:out[t['fieldName']]=LADDERS[t['spellId']][j]
    return out
def caps(key,path,weights,two=False,aim=None):
    """{rating: {from={talent: ranks}, {per cent, worth of a point of rating past it}...}} for a set of weights. The third step
    of Fury is for two weapons: with one, no blow is left to miss (updateSoftCaps of the reference)."""
    text=(SPECS/path/'spec.ts').read_text(encoding='utf8')
    # The constants of Mechanics are worth one rating each: a cap is given for a per cent.
    steps={}
    for name,cap in re.findall(r'\.withPseudoStat\(PseudoStat\.PseudoStat(\w+), ([\d.]+)\)',text):steps[name]=[[float(cap),0]]
    for name,points,after in re.findall(r'StatCap\.fromPseudoStat\(PseudoStat\.PseudoStat(\w+), \{\s*breakpoints: \[([^\]]*)\],.*?postCapEPs: \[([^\]]*)\]',text,re.S):
        rates=[float(v.split(' * ')[0]) for v in after.split(',')]
        assert all(v.split(' * ')[1:] in ([],['Mechanics.HIT_RATING_PER_HIT_PERCENT']) for v in after.split(',')),path
        steps[name]=[[float(p),r] for p,r in zip(points.split(','),rates,strict=True)]
    out={}
    for name,rows in steps.items():
        if name=='ReducedCritTakenPercent':continue
        kind='melee' if name in ('MeleeHitPercent','RangedHitPercent') else 'spell' if name=='SpellHitPercent' or name.startswith('SchoolHitPercent') else None
        word='hr' if kind else {'ExpertisePercent':'er'}[name]
        if not weights.get(word):continue
        if path=='warrior/dps' and word=='hr' and two:rows=[[8,0]]
        assert all(a[0]<b[0] for a,b in zip(rows,rows[1:])) and rows[-1][1]==0 and rows[0][1]<weights[word],(path,name,rows)
        talents_=dict(aims(key,kind)) if kind else {}
        if kind and aim:talents_[aim]=LADDERS[next(t['spellId'] for tree in json.loads((repo/'ui/sim/talents/trees'/(key.lower()+'.json')).read_text(encoding='utf-8')) for t in tree['talents'] if t['fieldName']==aim)][0]
        found=dict(steps=[[int(v) if v==int(v) else v for v in row] for row in rows],**{'from':talents_ or None})
        assert word not in out or out[word]==found,(path,word)
        out[word]=found
    return {w:{k:v for k,v in c.items() if v} for w,c in out.items()} or None
NAMES=json.loads((repo/'sim/siml/names.json').read_text(encoding='utf8'))
SPOTS=dict(zip(['head','neck','shoulder','back','chest','wrist','hands','waist','legs','feet','finger1','finger2','trinket1','trinket2','main_hand','off_hand','ranged'],SLOTS))
def number(entry):
    while isinstance(entry,dict):entry=entry.get('itemId',entry.get('effectId',entry.get('id',next(iter(entry.values())))))
    return entry
def outfit(path):
    """{slot: item}, {slot: enchant} and {slot: random suffix} of a gear file, in either format of the reference."""
    text=read(path)
    if path.endswith('.json'):
        data=json.loads(re.sub(r',(\s*[\]}])',r'\1',text))
        rows=(data.get('player',{}).get('equipment') or data)['items']
        return tuple({s:i[k] for s,i in zip(SLOTS,rows) if i.get(k)} for k in ('id','enchant','randomSuffix'))
    gear,ench,suffix={},{},{}
    for slot,item,rest in re.findall(r'^\s*('+'|'.join(SPOTS)+r')\s+(\w+)(.*)$',text,re.M):
        gear[SPOTS[slot]]=number(NAMES['items'][item])
        plus=re.search(r'\+\s*(\w+)',rest)
        if plus:ench[SPOTS[slot]]=number(NAMES['enchants'][plus[1]])
        rolled=re.match(r'\s+(of_\w+)',rest)
        if rolled:suffix[SPOTS[slot]]=number(NAMES['suffixes'][rolled[1]])
    assert len(gear)>12,path
    return gear,ench,suffix
def code(path,marker=None):
    text=read(path)
    if path.endswith('.siml'):return re.search(r'^talents "([\d-]+)"',text,re.M)[1]
    if path.endswith('.json'):return json.loads(text)['player']['talentsString']
    return re.search(r'export const '+marker+r'\b.*?talentsString: \'([\d-]+)\'',text,re.S)[1]
# Each role: its key, the spec of the reference that says what counts, its tree, the schools it deals when the spec
# covers several, its weights [key, file, constant, for two hands] and its builds [key, talents, outfits by tier]. The words are in
# Texts.lua: role.<class>.<key>, points.<class>.<key>, build.<class>.<key>.
# `two` is a role that fights with a two-handed weapon, though its spec of the reference covers those who fight with two:
# the other hand does not strike for it, and a heavy blow counts for its techniques (Path.lua). `mind` is a role that
# turns its Intelligence into attack power with a talent that everybody takes: it counts among what kills (Roles.lua).
# `also` names what counts beside the epStats: a Paladin who heals still kills with his seals and his judgements, a Druid
# with Wrath and Moonfire, and the reference weighs that damage by the power of their spells (dpsRefStat).
# A class that receives an engine says so here: engine="...", and fights=("arms","fury") when it leaves some roles out.
# engines=dict(elemental='caster',enhancement='mana') when it has two of them, engine being that of its first role (Stage.lua).
# `styles` names the priority list of the builds that it fights (WarriorProfiles.lua, PaladinCombat.lua), `sets` the plain
# statistics of the sets that the class can wear, `number` the class in the lists of consumables. `pet` goes with the
# styles: the saved sheets of a Paladin have always said that he has none.
W,P,D,S='warrior','priest','druid','shaman'
PLAIN={
 'Warrior':dict(color='D9B48A',first='arms',engine='rage',fights=('arms','fury','tank'),number=1,sets='tests/warrior_sets.json',
  styles=dict(arms='arms',fury='fury',fury2h='fury_2h',balanced='tank',threat='tank'),roles=[
  dict(key='arms',spec='warrior/dps',tree=1,two=True,weights=[('arms','warrior/dps/presets.ts','PreBiSArmsEpWeights')],
   builds=[('arms',('warrior/dps/presets.ts','ArmsTalents'),dict(pre='warrior/dps/gear_sets/prebis_arms.gear.json',bis='warrior/dps/gear_sets/bis_arms.gear.json'))]),
  dict(key='fury',spec='warrior/dps',tree=2,weights=[('fury','warrior/dps/presets.ts','PreBiSFuryEpWeights'),('fury2h','warrior/dps/presets.ts','PreBiSFury2HEpWeights',True)],
   builds=[('fury',('warrior/dps/presets.ts','FuryTalents'),dict(pre='warrior/dps/gear_sets/prebis_fury.gear.json',bis='warrior/dps/gear_sets/bis_fury.gear.json')),
    ('fury2h',('warrior/dps/presets.ts','Fury2HTalents'),dict(pre='warrior/dps/gear_sets/prebis_fury_2h.gear.json',bis='warrior/dps/gear_sets/bis_fury_2h.gear.json'))]),
  dict(key='tank',spec='warrior/protection',tree=3,weights=[('balanced','warrior/protection/presets.ts','PreBiSBalancedEpWeights'),('threat','warrior/protection/presets.ts','PreBiSOffensiveEpWeights')],
   builds=[('balanced',('warrior/protection/presets.ts','BalancedTalents'),dict(pre='warrior/protection/gear_sets/prebis_balanced.gear.json',bis='warrior/protection/gear_sets/bis_balanced.gear.json')),
    ('threat',('warrior/protection/presets.ts','OffensiveTalents'),dict(pre='warrior/protection/gear_sets/prebis_offensive.gear.json',bis='warrior/protection/gear_sets/bis_offensive.gear.json'))])],
  # The three raid builds, in a measured order (docs/GUERRIER.md). Sweeping Strikes and Death Wish stay at level 30, Mortal Strike
  # and Bloodthirst at 40: the fights see one creature and leave out what comes back in three minutes. Between them, Improved
  # Slam comes at 35 instead of 39, and Enrage before the last point of Furious Precision.
  roads=[('armsRoad','arms','improvedHeroicStrike=3 improvedRend=3 improvedOverpower=2 improvedTacticalMastery=3 angerManagement=1 deepWounds=3 spearingStrike=1 '
   'twohandedWeaponSpecialization=3 impale=1 sweepingStrikes=1 impale=2 bloodthrill=2 weaponmaster=1 improvedSlam=1 weaponmaster=5 mortalStrike=1 cruelty=5 unbridledWrath=5 enrage=5 '
   'recklessSwings=1 improvedSlam=2 improvedExecute=2 improvedBloodrage=1'),
   ('furyRoad','fury','cruelty=5 unbridledWrath=5 enrage=3 furiousPrecision=2 recklessSwings=1 improvedExecute=2 dualWieldSpecialization=2 deathWish=1 dualWieldSpecialization=5 '
   'improvedBerserkerRage=2 improvedWhirlwind=2 flurry=2 bloodthirst=1 flurry=3 improvedHeroicStrike=3 improvedRend=3 improvedTacticalMastery=3 improvedOverpower=2 angerManagement=1 '
   'deepWounds=3 impale=2 furiousPrecision=3 spearingStrike=1'),
   ('fury2hRoad','fury','cruelty=5 unbridledWrath=5 enrage=5 recklessSwings=1 improvedExecute=2 bloodCraze=2 deathWish=1 bloodCraze=3 improvedBerserkerRage=2 goreDrinker=1 '
   'improvedWhirlwind=2 flurry=3 bloodthirst=1 improvedHeroicStrike=3 improvedRend=3 improvedTacticalMastery=3 improvedOverpower=2 angerManagement=1 deepWounds=3 '
   'twohandedWeaponSpecialization=3 impale=2')]),
 # The four outfits of the first role are those of the fights stored with the tests (tests/combat_refs.json). They stay
 # first and in this order: ManaProfiles.lua finds his two rotations by their place.
 'Paladin':dict(color='F7A1CA',first='retribution',engine='mana',engines=dict(retribution='mana',holy='caster',tank='mana'),fights=('retribution','holy','tank'),styles=dict(retribution='unsealed_wrath',shock='holy_shock',tank='tank',threat='tank'),pet='PetNone',roles=[
  dict(key='retribution',spec='paladin/retribution',tree=3,two=True,weights=[('UnsealedWrath','paladin/retribution/presets.ts','UnsealedWrathEpWeights'),('HolyShock','paladin/retribution/presets.ts','HolyShockEpWeights')],
   builds=[('retribution',('paladin/retribution/builds/unsealed_wrath.siml',),dict(pre='paladin/retribution/gear_sets/default.gear.siml',bis='paladin/retribution/gear_sets/p1_unsealed_wrath.gear.siml')),
    ('shock',('paladin/retribution/builds/holy_shock.siml',),dict(pre='paladin/retribution/gear_sets/holy_shock.gear.siml',bis='paladin/retribution/gear_sets/p1_holy_shock.gear.siml'))]),
  dict(key='holy',spec='paladin/holy',tree=1,also=['SpellDamage','HolyDamage'],weights=[],
   builds=[('holy',('paladin/holy/presets.ts','HolyTalents'),dict(pre='paladin/holy/gear_sets/default.gear.json'))]),
  dict(key='tank',spec='paladin/protection',tree=2,weights=[],
   builds=[('tank',('paladin/protection/defaults.siml',),dict(pre='paladin/protection/gear_sets/default.gear.siml',bis='paladin/protection/gear_sets/balanced_bis.gear.siml')),
    ('threat',('paladin/protection/defaults.siml',),dict(bis='paladin/protection/gear_sets/offensive_bis.gear.siml'))])],
  # The same talents as the raid build at level 60, in the order of who levels: ten points, first those that give mana back,
  # open Seal of Command at level 20 instead of 24, then come his steps. A tenth less time from one monster to the next between
  # levels 20 and 23, the same afterwards (docs/VOLEUR-CHASSEUR-PALADIN.md).
  roads=[('retributionRoad','retribution','benediction=5 sanctifiedJudgement=3 improvedJudgement=2 sealOfCommand=1 pursuitOfJustice=2 conviction=2 twohandedWeaponSpecialization=3 '
   'sacredArbiter=1 conviction=3 vengeance=3 repentance=1 unyieldingFaith=1 championOfTheLight=5 unsealedWrath=1 divineStrength=5 improvedSeals=5 holyConduit=2 divineIntellect=5 precision=3'),
   # Who heals in dungeons on the way: his heals and their mana first. From the top of the tree, five points of Strength came
   # before them: Healing Light waited for level 20 instead of 15, Illumination ended at 31 instead of 24.
   ('holyRoad','holy','spiritualFocus=5 healingLight=3 reverence=2 illumination=5 divineFavor=1 infusionOfLight=2 oathOfLight=1 divinePrecision=1 holyShock=1 boundlessLight=2 divinePrecision=2 '
   'divineStrength=1 holyPower=5 lightsVigil=1 divineIntellect=5 divineStrength=5 precision=3 sacredDuty=2 toughness=5 anticipation=1')]),
 'Priest':dict(color='F0F0F0',first='shadow',engine='caster',fights=('shadow','smite','disc','holy'),roles=[
  # The cap of a Priest is that of a school. Shadow Focus helps his Shadow spells; Holy Precision already leaves nothing to
  # miss to a Holy one, and the weights of Smite are those of who has it.
  dict(key='shadow',spec='priest/dps',tree=3,aim='shadowFocus',schools=['shadow'],weights=[('shadow','priest/dps/presets.ts','ShadowEpWeights')],
   builds=[('shadow',('priest/dps/defaults.siml',),dict(pre='priest/dps/gear_sets/pre_raid.gear.siml',bis='priest/dps/defaults.siml'))]),
  dict(key='smite',spec='priest/dps',aim='shadowFocus',schools=['holy','shadow'],weights=[('smite','priest/dps/presets.ts','SmiteEpWeights')],
   builds=[('smite',('priest/dps/smite.siml',),dict(pre='priest/dps/gear_sets/smite.gear.json'))]),
  dict(key='disc',spec='priest/healer',tree=1,weights=[('discOne','priest/healer/presets.ts','DiscSingleTargetEpWeights'),('discRaid','priest/healer/presets.ts','DiscRaidHealingEpWeights')],
   builds=[('disc',('priest/healer/presets.ts','DiscTalents'),dict(pre='priest/healer/gear_sets/preraid.gear.json'))]),
  dict(key='holy',spec='priest/healer',tree=2,weights=[('holyOne','priest/healer/presets.ts','HolySingleTargetEpWeights'),('holyRaid','priest/healer/presets.ts','HolyRaidHealingEpWeights')],
   builds=[('holy',('priest/healer/presets.ts','HolyTalents'),dict(pre='priest/healer/gear_sets/preraid.gear.json'))])],
  # The raid build of the reference leaves out the two talents that every Priest levels with: a quarter more damage for the
  # wand, and Spirit Tap. Mind Flay at level 22, Shadowform at 42, then the mana of Discipline.
  roads=[('shadowRoad','shadow','wandSpecialization=2 spiritTap=5 improvedShadowWordPain=2 improvedMindBlast=3 mindFlay=1 improvedMindFlay=2 improvedMindBlast=5 '
   'vampiricEmbrace=1 shadowWeaving=3 shadowFocus=5 shadowReach=1 darkness=5 shadowform=1 twinDisciplines=3 mentalStrength=5 meditation=3 twinDisciplines=5 innerFocus=1 mentalAgility=3 shadowReach=2'),
   # With Smite, the talents of the raid from the first point on: only their order was searched.
   ('smiteRoad','smite','powerInLight=5 twinDisciplines=5 wandSpecialization=2 holyPrecision=3 mentalStrength=5 penance=1 holySpecialization=5 divineFury=5 meditation=3 mentalAgility=3 '
   'innerFocus=1 powerInfusion=1 twilightFocus=3 holyNova=1 spellWarding=1 searingLight=2 shadowFocus=3 silentResolve=2')]),
 # Both sets of talents of his page wear the same outfits.
 'Shaman':dict(color='5B86FF',first='enhancement',engine='mana',engines=dict(elemental='caster',enhancement='mana',restoration='caster'),fights=('elemental','enhancement','restoration'),roles=[
  dict(key='elemental',spec='shaman/elemental',tree=1,weights=[('elemental','shaman/elemental/presets.ts','DefaultEpWeights')],
   builds=[('elemental',('shaman/elemental/defaults.siml',),dict(pre='shaman/elemental/gear_sets/pre_raid.gear.siml',bis='shaman/elemental/defaults.siml')),
    ('focus',('shaman/elemental/presets.ts','ShamanisticFocusTalents'),dict(pre='shaman/elemental/gear_sets/pre_raid.gear.siml',bis='shaman/elemental/defaults.siml'))]),
  dict(key='enhancement',spec='shaman/enhancement',tree=2,two=True,mind=True,weights=[('enhancement','shaman/enhancement/presets.ts','PreRaidEpWeights')],
   builds=[('enhancement',('shaman/enhancement/defaults.siml',),dict(pre='shaman/enhancement/gear_sets/pre_raid.gear.siml',bis='shaman/enhancement/defaults.siml'))]),
  dict(key='restoration',spec='shaman/restoration',tree=3,also=['SpellDamage'],weights=[],builds=[('riptide',('shaman/restoration/presets.ts','RestorationTalents'),dict(pre='shaman_healer_pre_raid.gear.siml',bis='shaman_healer_raid.gear.siml'))])],
  # From the top of the trees, the raid builds of the reference learn Stormstrike at level 32 and Water Shield at 43. Here
  # each talent comes the day it opens: Mental Dexterity at 17, Stormstrike at 25, Flurry at 30, then what heals and refills;
  # Elemental Alacrity at 17, Clearcasting at 20; Water Shield at 20, Mana Tide at 25, Purification at 39, Riptide at 40.
  roads=[('enhancementRoad','enhancement','thunderingStrikes=5 mentalDexterity=3 improvedLightningShield=2 shamanisticFocus=1 elementalWeapons=3 anticipation=1 stormstrike=1 '
   'flurry=5 improvedStormstrike=2 mentalQuickness=2 spiritWeapons=1 maelstromWeapon=4 rageOfTheFarseer=1 maelstromWeapon=5 tidalFocus=5 mindfulness=3 improvedHealingWave=2 '
   'waterShield=1 improvedHealingWave=5 healingFocus=3 anticipation=3'),
   ('elementalRoad','elemental','concussion=5 elementalAlacrity=3 convection=2 elementalFocus=1 convection=3 callOfFlame=3 eyeOfTheStorm=3 trialByFire=2 callOfThunder=1 '
   'lightningOverload=3 earthbound=1 elementalFury=5 lightningMastery=1 tidalFocus=5 mindfulness=3 totemicFocus=2 waterShield=1 totemicFocus=5 naturalGrace=1 manaTideTotem=1 thunderingStrikes=4'),
   ('restorationRoad','restoration','tidalFocus=5 mindfulness=3 improvedHealingWave=2 waterShield=1 improvedHealingWave=5 healingFocus=1 manaTideTotem=1 tidalMastery=4 '
   'healingWay=3 naturesSwiftness=1 tidalMastery=5 purification=5 riptide=1 restorativeTotems=5 healingFocus=3 naturalGrace=3 ancestralHealing=3 totemicFocus=5 improvedReincarnation=2')]),
 'Mage':dict(color='69CCF0',first='frost',engine='caster',roles=[
  dict(key='arcane',spec='mage/dps',tree=1,schools=['arcane'],weights=[],
   builds=[('arcane',('mage/dps/presets.ts','ArcaneTalents'),dict(pre='mage/dps/gear_sets/preraid.gear.json',bis='mage/dps/gear_sets/raidArcane.gear.json')),('arcaneFire',('mage/dps/presets.ts','ArcaneFireTalents'),dict(pre='mage/dps/gear_sets/preraid.gear.json',bis='mage/dps/gear_sets/raidArcane.gear.json'))]),
  dict(key='fire',spec='mage/dps',tree=2,schools=['fire'],weights=[],
   builds=[('fire',('mage/dps/presets.ts','FireTalents'),dict(pre='mage/dps/gear_sets/preraidFire.gear.json',bis='mage/dps/gear_sets/raidFire.gear.json')),('frostfire',('mage/dps/presets.ts','FFBTalents'),dict(pre='mage/dps/gear_sets/preraidFire.gear.json',bis='mage/dps/gear_sets/raidFire.gear.json'))]),
  dict(key='frost',spec='mage/dps',tree=3,schools=['frost'],weights=[],
   builds=[('frost',('mage/dps/presets.ts','FrostIncinTalents'),dict(pre='mage/dps/gear_sets/preraidFrost.gear.json',bis='mage/dps/gear_sets/raidFrost.gear.json')),('frostMana',('mage/dps/presets.ts','FrostMedTalents'),dict(pre='mage/dps/gear_sets/preraidFrost.gear.json',bis='mage/dps/gear_sets/raidFrost.gear.json'))])],
  # The raid builds leave out the wand, or the free missiles of Missile Barrage, or both. Everybody who levels starts with
  # seven points of Arcane: a quarter more damage for the wand at level 11, then one Frostbolt or Fireball in five that pays
  # for five missiles at level 16. After them Ice Lance at 27, Shatter at 34, Ice Barrier at 47; Accelerant at 21, Ignite at
  # 28, Combustion at 49; for Arcane each talent the day it opens, Arcane Blast at 20, Arcane Wrath at 25, Arcane Power at 40.
  roads=[('frostRoad','frost','wandSpecialization=2 improvedChanneling=3 missileBarrage=2 improvedFrostbolt=5 precision=2 frostbite=3 iceLance=1 frostChanneling=3 precision=3 shatter=3 '
   'iceBlock=1 iceShards=1 fingersOfFrost=2 coldSnap=1 iceShards=3 wintersChill=5 iceBarrier=1 arcaneConcentration=5 improvedConeOfCold=3 iceShards=5 improvedBlizzard=3'),
   ('fireRoad','fire','wandSpecialization=2 improvedChanneling=3 missileBarrage=2 accelerant=5 precision=2 ignite=5 pyroblast=1 burningSoul=3 impact=1 heatingUp=1 masterOfElements=3 impact=2 '
   'criticalMass=3 blastWave=1 impact=3 firePower=3 improvedScorch=3 combustion=1 incineration=4 arcaneConcentration=5 precision=3'),
   ('arcaneRoad','arcane','wandSpecialization=2 improvedChanneling=3 missileBarrage=2 arcaneSubtlety=2 arcaneConcentration=1 arcaneBlast=1 arcaneConcentration=4 arcaneImpact=1 arcaneWrath=1 '
   'arcaneConcentration=5 arcaneMeditation=3 arcaneImpact=3 presenceOfMind=1 arcaneMind=5 arcaneInstability=2 arcanePower=1 arcaneInstability=3 improvedChanneling=5 precision=3 accelerant=5 incineration=5 burningSoul=3 arcaneResilience=1')]),
 'Warlock':dict(color='A898DA',first='affliction',engine='caster',roles=[
  dict(key='affliction',spec='warlock/dps',tree=1,also=['HP5'],schools=['shadow'],weights=[],
   builds=[('wrack',('warlock/dps/builds/aff_wrack.build.json',),dict(pre='warlock/dps/gear_sets/aff_wrack_preraid.gear.json',bis='warlock/dps/gear_sets/aff_wrack.gear.json')),('ruin',('warlock/dps/builds/sm_ruin.build.json',),dict(pre='warlock/dps/gear_sets/aff_wrack_preraid.gear.json',bis='warlock/dps/gear_sets/sm_ruin.gear.json'))]),
  dict(key='demonology',spec='warlock/dps',tree=2,also=['HP5'],schools=['shadow','fire'],weights=[],
   builds=[('demoFire',('warlock/dps/builds/demo_fire_brand.build.json',),dict(pre='warlock/dps/gear_sets/demo_fire_brand_preraid.gear.json',bis='warlock/dps/gear_sets/demo_fire_brand.gear.json')),('demoShadow',('warlock/dps/builds/demo_shadow_brand.build.json',),dict(pre='warlock/dps/gear_sets/demo_shadow_brand_preraid.gear.json',bis='warlock/dps/gear_sets/demo_shadow_brand.gear.json'))]),
  dict(key='destruction',spec='warlock/dps',tree=3,also=['HP5'],schools=['fire','shadow'],weights=[],
   builds=[('destruction',('warlock/dps/builds/destro.build.json',),dict(pre='warlock/dps/gear_sets/destro_preraid.gear.json',bis='warlock/dps/gear_sets/destro.gear.json'))])],
  # From the top of their trees, the raid builds of the reference make Corruption instant at level 21, or never, light
  # Conflagrate at 33, and leave out what a Warlock alone lives on. Here each talent comes the day it opens, at the steps of the guides
  # written for this version. Affliction: Corruption instant at 14, Improved Drains before Drain Life takes the place of the wand at
  # 30, Siphon Life at 30, Wrack at 40. Demonology: Demonic Brand at 27, Soul Link at 30, Demonic Pact at 40. Destruction: the talents
  # of the raid build, with Shadowburn at 20, Conflagrate at 25 and Incinerate at 40 (docs/DEMONISTE.md).
  roads=[('afflictionRoad','affliction','improvedCorruption=5 suppression=5 improvedLifeTap=2 improvedDrains=3 nightfall=2 felConcentration=3 siphonLife=1 soulSiphon=3 improvedBaneOfAgony=1 '
   'shadowMastery=5 wrack=1 improvedBaneOfAgony=2 malevolence=5 pandemic=3 demonicEmbrace=5 felVitality=3 demonicAegis=2 demonicSacrifice=1'),
   ('demonologyRoad','demonology','unholyPower=5 demonicEnergies=2 felVitality=3 demonicSacrifice=1 masterSummoner=2 improvedSayaad=2 demonicBrand=3 felDomination=1 improvedSayaad=3 soulLink=1 '
   'demonicKnowledge=3 demonicEmbrace=1 masterDemonologist=5 demonicPact=1 improvedCorruption=5 improvedLifeTap=2 improvedDrains=3 suppression=5 pandemic=3 malevolence=2'),
   ('destructionRoad','destruction','bane=5 aftermath=5 shadowburn=1 ruin=4 conflagrate=1 agonizingFlames=3 ruin=5 fireAndBrimstone=3 baneOfHavoc=1 cataclysm=1 shadowAndFlame=5 incinerate=1 '
   'cataclysm=3 suppression=5 improvedCorruption=5 improvedLifeTap=2 improvedBaneOfAgony=2 pandemic=3 amplifyCurse=1')]),
 # The Balance Druid fights with spells (DruidCombat.lua), the cat and the bear with an engine of their own (DruidCat.lua, DruidBear.lua).
 # The healer keeps statistics.
 'Druid':dict(color='FF9B4A',first='cat',engine='mana',engines=dict(balance='caster',cat='mana',bear='mana'),fights=('balance','cat','bear'),styles=dict(cat='cat',hybrid='hybrid',bear='bear'),roles=[
  dict(key='balance',spec='druid/balance',tree=1,weights=[('balance','druid/balance/presets.ts','DefaultEpWeights')],
   builds=[('balance',('druid/balance/defaults.siml',),dict(pre='druid/balance/gear_sets/pre_raid.gear.siml',bis='druid/balance/defaults.siml'))]),
  dict(key='cat',spec='druid/feralcat',tree=2,weights=[('cat','druid/feral_ep.ts','CatEp')],forms=True,
   builds=[('cat',('druid/feralcat/presets.ts','CatTalents'),dict(bis='druid/feralcat/gear_sets/cat.gear.siml')),('hybrid',('druid/feralcat/presets.ts','HybridTalents'),dict(bis='druid/feralcat/gear_sets/hybrid.gear.siml'))]),
  dict(key='bear',spec='druid/feralbear',tree=2,weights=[('bear','druid/feralbear/ep.ts','BearEp')],forms=True,
   builds=[('bear',('druid/feralbear/presets.ts','BearTalents'),dict(bis='druid/feralbear/gear_sets/bear.gear.siml'))]),
  dict(key='restoration',spec='druid/restoration',tree=3,also=['SpellDamage'],weights=[],builds=[])],
  # The three raid builds, in a measured order (docs/DRUIDE.md). Balance: Nature's Reach and Insect Swarm before five points of
  # Genesis, Eclipse before Nature's Grace, Moonkin Form still at 40. The cat, from level 20: Sharpened Claws and Savage Fury
  # before Shredding Attacks.
  roads=[('balanceRoad','balance','starlightWrath=5 naturesReach=2 moonglow=3 moonAndStars=2 naturesMajesty=2 naturesSplendor=1 insectSwarm=1 vengeance=5 eclipse=3 naturesGrace=1 '
   'genesis=5 moonkinForm=1 heartOfTheWild=5 naturalist=5 reflection=3 dreamstate=2 naturesFocus=5'),
   ('catRoad','cat','ferocity=5 furor=3 feralSwiftness=2 savageFury=2 sharpenedClaws=2 feralCharge=1 predatoryStrikes=3 bloodFrenzy=2 leaderOfThePack=1 naturalInstinct=2 '
   'shreddingAttacks=3 rendAndTear=3 predatoryDiscipline=1 shiftingPower=1 rendAndTear=5 heartOfTheWild=5 naturalist=5 genesis=5 naturesMajesty=2 naturesReach=1'),
   ('hybridRoad','cat','ferocity=5 feralSwiftness=2 feralInstinct=3 savageFury=2 sharpenedClaws=2 feralCharge=1 predatoryStrikes=3 predatoryDiscipline=1 thickHide=1 '
   'leaderOfThePack=1 thickHide=3 naturalInstinct=2 rendAndTear=4 lacerate=1 shiftingPower=1 rendAndTear=5 primalBite=1 heartOfTheWild=5 naturalist=5 genesis=5 '
   'naturesMajesty=1 naturesReach=2')]),
}
# What tools/warrior_bench.go measured with the sets of a class (RS_SETS=1), in the words of Gear.lua.
SETS=dict(StatStrength='str',StatAgility='agi',StatStamina='sta',StatAttackPower='ap',StatSpellDamage='sp',StatHitRating='hr',StatCritRating='cr',StatExpertiseRating='er',
    PseudoStatMeleeHitPercent='hit',PseudoStatSpellHitPercent='sh',PseudoStatMeleeCritPercent='crit',PseudoStatSpellCritPercent='sc',PseudoStatExpertisePercent='exp',PseudoStatMeleeSpeedMultiplier='speed')
def set_stats(path):
    """{set: {pieces: statistics}}. A rating already gives its percentages, Strength its attack power, and one per cent of
    speed is written 1, as on the pieces."""
    out={}
    for id,steps in json.loads((root/path).read_text(encoding='utf8')).items():
        rows={}
        for pieces,raw in steps.items():
            row={SETS[k]:v for k,v in raw.items() if k in SETS}
            if 'speed' in row:row['speed']=round(row['speed']*100,6)
            if 'ap' in row:row['ap']-=2*row.get('str',0)
            for rating,keys in dict(hr=('hit','sh'),cr=('crit','sc'),er=('exp',)).items():
                if rating in row:
                    for k in keys:row[k]=round(row.get(k,0)-row[rating]/PER[rating],6)
            row={k:int(v) if v==int(v) else v for k,v in row.items() if v}
            if row:rows[int(pieces)]=row
        if rows:out[int(id)]=rows
    return out
def drinks(who):
    """The consumables that the Rogue's catalogue leaves out (tools/generate.py) and this class can use, with the rage
    they give."""
    db=json.loads((repo/'assets/database/db.json').read_text(encoding='utf8'))
    raw=(repo/'sim/core/spelldata/spells_auto_gen.go').read_text(encoding='utf8')
    spells={int(q.split(',')[0]):q for q in raw.split('\n\t{ID: ')[1:]}
    icons={q['id']:q.get('icon') for q in db['itemIcons']}
    def value(row,key):
        m=re.search(r'\b'+key+r': (-?[\d.]+)',row);return float(m[1]) if m else 0
    out={}
    for i in db['consumables']:
        only=i.get('classAllowlist') or ()
        if who not in only or 4 in only:continue
        e=i['itemEffects'][0];row=spells[e['buffId']]
        stats={n:v for n,v in zip(('str','agi','sta'),i['unitStats']['stats']) if v}
        data=dict(name=i['name'],kind=i['type'],icon=icons.get(i['id']),stats=stats,category=i['categoryId'],duration=value(row,'DurationMs')/1000,cd=e['onUse']['categoryCooldownMs']/1000)
        for line in row.splitlines():
            if 'E_ENERGIZE,' in line and value(line,'Misc')==1:
                n,spread=value(line,'BasePoints')/10,value(line,'Variance')/2
                data['rage']=[round(n*(1-spread),3),round(n*(1+spread),3)]
        out[i['id']]=data
    return out
def stones(who):
    """What a class makes for its own weapon and nobody else can use: the firestones and the spellstones of the Warlock, that a
    Soul Shard pays for. An oil goes on the same weapon beside one of them (WeaponImbue, sim/core/database.go)."""
    db=json.loads((repo/'assets/database/db.json').read_text(encoding='utf8'))
    icons={q['id']:q.get('icon') for q in db['itemIcons']}
    out={}
    for i in db['consumables']:
        if i.get('classAllowlist')!=[who] or not i.get('temporaryEnchant'):continue
        given=i['temporaryEnchant']['unitStats']
        out[i['id']]=dict(name=i['name'],kind=6,icon=icons.get(i['id']),stats={k:int(v) if v==int(v) else v for k,v in numbers(given['stats'],given['pseudoStats']).items()},level=i['lvl'],made=True)
    assert out,who
    return out
def roads(key,c):
    """The ways to level of a class, written by hand above when the builds of the reference are only those of a raid: each
    talent up to this rank, in this order (Companion.lua). The code of the whole comes from the order."""
    trees=json.loads((repo/'ui/sim/talents/trees'/(key.lower()+'.json')).read_text(encoding='utf-8'))
    most={t['fieldName']:t['maxPoints'] for tree in trees for t in tree['talents']}
    out=[];strikes={r['key'] for r in c.get('roles',()) if spec(r['spec'])[1]=='kill' and r['key'] in c.get('fights',(r['key'],))}
    for name,role,order in c.get('roads',()):
        ranks={}
        for step in order.split():
            word,n=step.split('=');assert ranks.get(word,0)<int(n)<=most[word],(name,step)
            ranks[word]=int(n)
        assert sum(ranks.values())==51,(name,sum(ranks.values()))
        # measured: tools/roads.py found no order that saves more than two per cent of the time. Its fights are those of who strikes.
        out.append(dict(name=key.upper()+'.'+name,**({'role':role} if role else {}),**({} if role and role not in strikes else {'measured':True}),order=order,code='-'.join(''.join(str(ranks.get(t['fieldName'],0)) for t in tree['talents']).rstrip('0') for tree in trees).rstrip('-')))
    return ['module.roads='+lua(out)] if out else []
def plain(key,c):
    token=key.upper()
    roles,profiles,models=[],[],[]
    for r in c['roles']:
        stats,side=spec(r['spec'])
        schools=set(r.get('schools',()))
        ways=[w for w,n in (('melee','MainHandDps'),('spell','SpellDamage'),('spell','HealingPower')) if n in stats]
        stats+=r.get('also',[])
        counts=[]
        for name in stats:
            if name in RATING:
                base,percent=RATING[name];found=[base]+[percent[w] for w in ways if w in percent]
            else:found=COUNT[name]
            counts+=[k for k in found if k not in counts and k not in ('mh','oh') and not (k in SCHOOLS and schools and k not in schools)]
        assert not schools-set(counts),(key,r['key'])
        if r.get('forms'):counts.append('feral')
        roles.append(dict(key=r['key'],side=side,tree=r.get('tree'),counts=counts,main='MainHandDps' in stats,off='OffHandDps' in stats and not r.get('two'),two=r.get('two'),mind=r.get('mind'),forms=r.get('forms'),weights=[w[0] for w in r['weights']] or None))
        # A fourth field: these weights are for a two-handed weapon.
        for name,path,marker,*two in r['weights']:
            each=weights(path,marker,ways,counts,r.get('forms'))
            profiles.append(dict(key=name,role=r['key'],two=bool(two),weights=each,caps=caps(key,r['spec'],each,bool(two) or r.get('two'),r.get('aim')) if side!='heal' else None))
        for name,where,outfits in r['builds']:
            talents_=code(*where)
            style=c.get('styles',{}).get(name);pet=c.get('pet') if style else None
            for tier in ('pre','bis'):
                if tier in outfits:
                    gear,ench,suffix=outfit(outfits[tier]);models.append(dict(name=token+'.'+name,role=r['key'],code=talents_,style=style,tier=tier,pet=pet,gear=gear,ench=ench,suffix=suffix or None))
            if not outfits:models.append(dict(name=token+'.'+name,role=r['key'],code=talents_,style=style))
    clean=lambda rows:[{k:v for k,v in x.items() if v is not None and v is not False} for x in rows]
    write(key,['-- Generated by tools/gear_modules.py from WoWSims Forever '+revision+' (MIT)',
        'local module=DeltaSimClasses.register("'+token+'",'+table(mode='equipment',color=c['color'],first=c['first'],dual=ABLE[token]['dual'],engine=c.get('engine'),engines=c.get('engines'),fights={k:True for k in c.get('fights',())} or None)+')',
        'if not module then return end','module.roles='+lua(clean(roles)),'module.profiles='+lua(clean(profiles)),*talents(key),'module.builds='+lua(clean(models)),*roads(key,c),
        *(['module.consumes='+lua(stones(9))] if key=='Warlock' else []),
        *(['module.consumes='+lua({id:x for id,x in drinks(11).items() if x['stats']}),*cat_rows.lines(lua)] if key=='Druid' else []),
        *(striker_effects.lines(key.upper(),lua) if key.upper() in striker_effects.CLASSES else []),
        *(['module.sets='+lua(warrior_effects.whole(set_stats(c['sets']),c['sets'])),'module.consumes='+lua(drinks(c['number'])),*warrior_effects.lines(lua)] if key=='Warrior' else [])])
    print(key,len(roles),'roles,',len(profiles),'sets of weights,',len(models),'builds')
if __name__=='__main__':
    for key,c in classes.items():build(key,c)
    for key,c in PLAIN.items():plain(key,c)
