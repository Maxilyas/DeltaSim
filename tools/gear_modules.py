"""Build the module of each class but the Rogue: talents, known builds, weights, roles, pets. The equipment, the
enchants and the suffixes are in Gear.lua (tools/gear.py), what a class may wear included.

The Hunter has an engine and one way to be played (engine="mana", ManaProfiles.lua). For the others the module says how
the class can be played (roles), which statistics count for each way (epStats of the reference) and the weights that the
reference publishes for it, if any. Some of them have an engine too: the Paladin the Hunter's, for one role of his three,
the Warrior his own (engine="rage"), for two, the Mage (engine="caster", CasterProfiles.lua). docs/CLASSES.md says what
each step asks for."""
import json,re
from pathlib import Path
from gear import ABLE,pinned
import warrior_effects
from source_rows import lua
root=Path(__file__).resolve().parents[1]
repo=root/'.ref/forever'
revision=pinned()
classes={
 'Hunter':dict(name='Chasseur',slot='Distance',spec='hunter/dps',dual=True,color='AAD974',reference='1 EP = 1 point d’agilité',
    profiles=[('Turret','Distance','Tirs à distance',19434),('Weave','Hybride','Tirs et mêlée',2643),('Melee','Mêlée','Corps à corps',2973)])
}
names=dict(Strength='str',Agility='agi',Intellect='int',SpellDamage='sp',HolyDamage='holy',SpellPiercing='pierce',
    Spirit='spi',AttackPower='ap',RangedAttackPower='rap',HitRating='hr',CritRating='cr',HasteRating='haste',
    ArmorPenetration='arp',ExpertiseRating='er',MP5='mp5',MainHandDps='mh',OffHandDps='oh',RangedDps='bow',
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
        result.append(dict(key=key,name=label,description=description,spell=spell,weights=values))
    return result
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
        *class_data(key),*(hunter_pets() if key=='Hunter' else [])])
    print(key)
# ---- the classes without an engine
SPECS=repo/'ui/specs'
# The numbers of the reference in the words of Gear.lua. A role also reads the percentages that a rating gives: the
# melee ones, the spell ones, or both.
COUNT=dict(Strength=['str'],Agility=['agi'],Stamina=['sta'],Intellect=['int'],Spirit=['spi'],HealingPower=['heal'],SpellDamage=['sp'],
    ArcaneDamage=['arcane'],FireDamage=['fire'],FrostDamage=['frost'],HolyDamage=['holy'],NatureDamage=['nature'],ShadowDamage=['shadow'],SpellPiercing=['pierce'],
    AttackPower=['ap'],ArmorPenetration=['arp'],PhysicalDamage=['phys'],DefenseRating=['def'],BlockRating=['block','blockp'],BlockValue=['blockv'],
    DodgeRating=['dodge','dodgep'],ParryRating=['parry','parryp'],Armor=['armorValue'],BonusArmor=['armorValue'],ArmorNoMods=['armorValue'],Mana=['mana'],MP5=['mp5'],HP5=['hp5'],
    FeralCombatSkill=['feralSkill'],MainHandDps=['mh'],OffHandDps=['oh'],RangedHitPercent=['rhit'],SchoolHitPercentHoly=['holyHit'])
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
NAMES=json.loads((repo/'sim/siml/names.json').read_text(encoding='utf8'))
SPOTS=dict(zip(['head','neck','shoulder','back','chest','wrist','hands','waist','legs','feet','finger1','finger2','trinket1','trinket2','main_hand','off_hand','ranged'],SLOTS))
def number(entry):
    while isinstance(entry,dict):entry=entry.get('itemId',entry.get('effectId',entry.get('id',next(iter(entry.values())))))
    return entry
def outfit(path):
    """{slot: item} and {slot: enchant} of a gear file, in either format of the reference."""
    text=(SPECS/path).read_text(encoding='utf8')
    if path.endswith('.json'):
        data=json.loads(re.sub(r',(\s*[\]}])',r'\1',text))
        rows=(data.get('player',{}).get('equipment') or data)['items']
        return {s:i['id'] for s,i in zip(SLOTS,rows) if i.get('id')},{s:i['enchant'] for s,i in zip(SLOTS,rows) if i.get('enchant')}
    gear,ench={},{}
    for slot,item,rest in re.findall(r'^\s*('+'|'.join(SPOTS)+r')\s+(\w+)(.*)$',text,re.M):
        gear[SPOTS[slot]]=number(NAMES['items'][item])
        plus=re.search(r'\+\s*(\w+)',rest)
        if plus:ench[SPOTS[slot]]=number(NAMES['enchants'][plus[1]])
    assert len(gear)>12,path
    return gear,ench
def code(path,marker=None):
    text=(SPECS/path).read_text(encoding='utf8')
    if path.endswith('.siml'):return re.search(r'^talents "([\d-]+)"',text,re.M)[1]
    if path.endswith('.json'):return json.loads(text)['player']['talentsString']
    return re.search(r'export const '+marker+r'\b.*?talentsString: \'([\d-]+)\'',text,re.S)[1]
# Each role: its key, the spec of the reference that says what counts, its tree, the schools it deals when the spec
# covers several, its weights [key, file, constant, for two hands] and its builds [key, talents, outfits by tier]. The words are in
# Texts.lua: role.<class>.<key>, points.<class>.<key>, build.<class>.<key>.
# `also` names what counts beside the epStats: a Paladin who heals still kills with his seals and his judgements, and the
# reference weighs that damage by the power of his spells (dpsRefStat).
# A class that receives an engine says so here: engine="...", and fights=("arms","fury") when it leaves some roles out.
# `styles` names the priority list of the builds that it fights (WarriorProfiles.lua, PaladinCombat.lua), `sets` the plain
# statistics of the sets that the class can wear, `number` the class in the lists of consumables. `pet` goes with the
# styles: the saved sheets of a Paladin have always said that he has none.
W,P,D,S='warrior','priest','druid','shaman'
PLAIN={
 'Warrior':dict(color='D9B48A',first='arms',engine='rage',fights=('arms','fury'),number=1,sets='tests/warrior_sets.json',
  styles=dict(arms='arms',fury='fury',fury2h='fury_2h'),roles=[
  dict(key='arms',spec='warrior/dps',tree=1,weights=[('arms','warrior/dps/presets.ts','PreBiSArmsEpWeights')],
   builds=[('arms',('warrior/dps/presets.ts','ArmsTalents'),dict(pre='warrior/dps/gear_sets/prebis_arms.gear.json',bis='warrior/dps/gear_sets/bis_arms.gear.json'))]),
  dict(key='fury',spec='warrior/dps',tree=2,weights=[('fury','warrior/dps/presets.ts','PreBiSFuryEpWeights'),('fury2h','warrior/dps/presets.ts','PreBiSFury2HEpWeights',True)],
   builds=[('fury',('warrior/dps/presets.ts','FuryTalents'),dict(pre='warrior/dps/gear_sets/prebis_fury.gear.json',bis='warrior/dps/gear_sets/bis_fury.gear.json')),
    ('fury2h',('warrior/dps/presets.ts','Fury2HTalents'),dict(pre='warrior/dps/gear_sets/prebis_fury_2h.gear.json',bis='warrior/dps/gear_sets/bis_fury_2h.gear.json'))]),
  dict(key='tank',spec='warrior/protection',tree=3,weights=[('balanced','warrior/protection/presets.ts','PreBiSBalancedEpWeights'),('threat','warrior/protection/presets.ts','PreBiSOffensiveEpWeights')],
   builds=[('balanced',('warrior/protection/presets.ts','BalancedTalents'),dict(pre='warrior/protection/gear_sets/prebis_balanced.gear.json',bis='warrior/protection/gear_sets/bis_balanced.gear.json')),
    ('threat',('warrior/protection/presets.ts','OffensiveTalents'),dict(pre='warrior/protection/gear_sets/prebis_offensive.gear.json',bis='warrior/protection/gear_sets/bis_offensive.gear.json'))])]),
 # The three outfits of the first role are those of the fights stored with the tests (tests/combat_refs.json). They stay
 # first and in this order: ManaProfiles.lua finds his two rotations by their place.
 'Paladin':dict(color='F7A1CA',first='retribution',engine='mana',fights=('retribution',),styles=dict(retribution='unsealed_wrath',shock='holy_shock'),pet='PetNone',roles=[
  dict(key='retribution',spec='paladin/retribution',tree=3,weights=[('UnsealedWrath','paladin/retribution/presets.ts','UnsealedWrathEpWeights'),('HolyShock','paladin/retribution/presets.ts','HolyShockEpWeights')],
   builds=[('retribution',('paladin/retribution/builds/unsealed_wrath.siml',),dict(pre='paladin/retribution/gear_sets/default.gear.siml',bis='paladin/retribution/gear_sets/p1_unsealed_wrath.gear.siml')),
    ('shock',('paladin/retribution/builds/holy_shock.siml',),dict(pre='paladin/retribution/gear_sets/holy_shock.gear.siml'))]),
  dict(key='holy',spec='paladin/holy',tree=1,also=['SpellDamage','HolyDamage'],weights=[],
   builds=[('holy',('paladin/holy/presets.ts','HolyTalents'),dict(pre='paladin/holy/gear_sets/default.gear.json'))]),
  dict(key='tank',spec='paladin/protection',tree=2,weights=[],
   builds=[('tank',('paladin/protection/defaults.siml',),dict(pre='paladin/protection/gear_sets/default.gear.siml',bis='paladin/protection/gear_sets/balanced_bis.gear.siml')),
    ('threat',('paladin/protection/defaults.siml',),dict(bis='paladin/protection/gear_sets/offensive_bis.gear.siml'))])]),
 'Priest':dict(color='F0F0F0',first='shadow',roles=[
  dict(key='shadow',spec='priest/dps',tree=3,schools=['shadow'],weights=[('shadow','priest/dps/presets.ts','ShadowEpWeights')],
   builds=[('shadow',('priest/dps/defaults.siml',),dict(pre='priest/dps/gear_sets/pre_raid.gear.siml',bis='priest/dps/defaults.siml'))]),
  dict(key='smite',spec='priest/dps',schools=['holy','shadow'],weights=[('smite','priest/dps/presets.ts','SmiteEpWeights')],builds=[]),
  dict(key='disc',spec='priest/healer',tree=1,weights=[('discOne','priest/healer/presets.ts','DiscSingleTargetEpWeights'),('discRaid','priest/healer/presets.ts','DiscRaidHealingEpWeights')],
   builds=[('disc',('priest/healer/presets.ts','DiscTalents'),dict(pre='priest/healer/gear_sets/preraid.gear.json'))]),
  dict(key='holy',spec='priest/healer',tree=2,weights=[('holyOne','priest/healer/presets.ts','HolySingleTargetEpWeights'),('holyRaid','priest/healer/presets.ts','HolyRaidHealingEpWeights')],
   builds=[('holy',('priest/healer/presets.ts','HolyTalents'),dict(pre='priest/healer/gear_sets/preraid.gear.json'))])]),
 'Shaman':dict(color='5B86FF',first='enhancement',roles=[
  dict(key='elemental',spec='shaman/elemental',tree=1,weights=[('elemental','shaman/elemental/presets.ts','DefaultEpWeights')],
   builds=[('elemental',('shaman/elemental/defaults.siml',),dict(pre='shaman/elemental/gear_sets/pre_raid.gear.siml',bis='shaman/elemental/defaults.siml')),
    ('focus',('shaman/elemental/presets.ts','ShamanisticFocusTalents'),{})]),
  dict(key='enhancement',spec='shaman/enhancement',tree=2,weights=[('enhancement','shaman/enhancement/presets.ts','PreRaidEpWeights')],
   builds=[('enhancement',('shaman/enhancement/defaults.siml',),dict(pre='shaman/enhancement/gear_sets/pre_raid.gear.siml',bis='shaman/enhancement/defaults.siml'))]),
  dict(key='restoration',spec='shaman/restoration',tree=3,weights=[],builds=[('riptide',('shaman/restoration/presets.ts','RestorationTalents'),{})])]),
 'Mage':dict(color='69CCF0',first='frost',engine='caster',roles=[
  dict(key='arcane',spec='mage/dps',tree=1,schools=['arcane'],weights=[],
   builds=[('arcane',('mage/dps/presets.ts','ArcaneTalents'),dict(pre='mage/dps/gear_sets/preraid.gear.json',bis='mage/dps/gear_sets/raidArcane.gear.json')),('arcaneFire',('mage/dps/presets.ts','ArcaneFireTalents'),dict(pre='mage/dps/gear_sets/preraid.gear.json',bis='mage/dps/gear_sets/raidArcane.gear.json'))]),
  dict(key='fire',spec='mage/dps',tree=2,schools=['fire'],weights=[],
   builds=[('fire',('mage/dps/presets.ts','FireTalents'),dict(pre='mage/dps/gear_sets/preraidFire.gear.json',bis='mage/dps/gear_sets/raidFire.gear.json')),('frostfire',('mage/dps/presets.ts','FFBTalents'),dict(pre='mage/dps/gear_sets/preraidFire.gear.json',bis='mage/dps/gear_sets/raidFire.gear.json'))]),
  dict(key='frost',spec='mage/dps',tree=3,schools=['frost'],weights=[],
   builds=[('frost',('mage/dps/presets.ts','FrostIncinTalents'),dict(pre='mage/dps/gear_sets/preraidFrost.gear.json',bis='mage/dps/gear_sets/raidFrost.gear.json')),('frostMana',('mage/dps/presets.ts','FrostMedTalents'),dict(pre='mage/dps/gear_sets/preraidFrost.gear.json',bis='mage/dps/gear_sets/raidFrost.gear.json'))])]),
 'Warlock':dict(color='A898DA',first='affliction',roles=[
  dict(key='affliction',spec='warlock/dps',tree=1,schools=['shadow'],weights=[],
   builds=[('wrack',('warlock/dps/builds/aff_wrack.build.json',),dict(bis='warlock/dps/gear_sets/aff_wrack.gear.json')),('ruin',('warlock/dps/builds/sm_ruin.build.json',),dict(bis='warlock/dps/gear_sets/sm_ruin.gear.json'))]),
  dict(key='demonology',spec='warlock/dps',tree=2,schools=['shadow','fire'],weights=[],
   builds=[('demoFire',('warlock/dps/builds/demo_fire_brand.build.json',),dict(bis='warlock/dps/gear_sets/demo_fire_brand.gear.json')),('demoShadow',('warlock/dps/builds/demo_shadow_brand.build.json',),dict(bis='warlock/dps/gear_sets/demo_shadow_brand.gear.json'))]),
  dict(key='destruction',spec='warlock/dps',tree=3,schools=['fire','shadow'],weights=[],
   builds=[('destruction',('warlock/dps/builds/destro.build.json',),dict(bis='warlock/dps/gear_sets/destro.gear.json'))])]),
 'Druid':dict(color='FF9B4A',first='cat',roles=[
  dict(key='balance',spec='druid/balance',tree=1,weights=[('balance','druid/balance/presets.ts','DefaultEpWeights')],
   builds=[('balance',('druid/balance/defaults.siml',),dict(pre='druid/balance/gear_sets/pre_raid.gear.siml',bis='druid/balance/defaults.siml'))]),
  dict(key='cat',spec='druid/feralcat',tree=2,weights=[('cat','druid/feral_ep.ts','CatEp')],forms=True,
   builds=[('cat',('druid/feralcat/presets.ts','CatTalents'),dict(bis='druid/feralcat/gear_sets/cat.gear.siml')),('hybrid',('druid/feralcat/presets.ts','HybridTalents'),dict(bis='druid/feralcat/gear_sets/hybrid.gear.siml'))]),
  dict(key='bear',spec='druid/feralbear',tree=2,weights=[('bear','druid/feralbear/ep.ts','BearEp')],forms=True,
   builds=[('bear',('druid/feralbear/presets.ts','BearTalents'),dict(bis='druid/feralbear/gear_sets/bear.gear.siml'))]),
  dict(key='restoration',spec='druid/restoration',tree=3,weights=[],builds=[])]),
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
        roles.append(dict(key=r['key'],side=side,tree=r.get('tree'),counts=counts,main='MainHandDps' in stats,off='OffHandDps' in stats,forms=r.get('forms'),weights=[w[0] for w in r['weights']] or None))
        # A fourth field: these weights are for a two-handed weapon.
        for name,path,marker,*two in r['weights']:profiles.append(dict(key=name,role=r['key'],two=bool(two),weights=weights(path,marker,ways,counts,r.get('forms'))))
        for name,where,outfits in r['builds']:
            talents_=code(*where)
            style=c.get('styles',{}).get(name);pet=c.get('pet') if style else None
            for tier in ('pre','bis'):
                if tier in outfits:
                    gear,ench=outfit(outfits[tier]);models.append(dict(name=token+'.'+name,role=r['key'],code=talents_,style=style,tier=tier,pet=pet,gear=gear,ench=ench))
            if not outfits:models.append(dict(name=token+'.'+name,role=r['key'],code=talents_,style=style))
    clean=lambda rows:[{k:v for k,v in x.items() if v is not None and v is not False} for x in rows]
    write(key,['-- Generated by tools/gear_modules.py from WoWSims Forever '+revision+' (MIT)',
        'local module=DeltaSimClasses.register("'+token+'",'+table(mode='equipment',color=c['color'],first=c['first'],dual=ABLE[token]['dual'],engine=c.get('engine'),fights={k:True for k in c.get('fights',())} or None)+')',
        'if not module then return end','module.roles='+lua(clean(roles)),'module.profiles='+lua(clean(profiles)),*talents(key),'module.builds='+lua(clean(models)),
        *(['module.sets='+lua(warrior_effects.whole(set_stats(c['sets']),c['sets'])),'module.consumes='+lua(drinks(c['number'])),*warrior_effects.lines(lua)] if key=='Warrior' else [])])
    print(key,len(roles),'roles,',len(profiles),'sets of weights,',len(models),'builds')
if __name__=='__main__':
    for key,c in classes.items():build(key,c)
    for key,c in PLAIN.items():plain(key,c)
