"""What the Warrior's own pieces do beyond their statistics: two-handed weapons, plate, pieces of the class, sets.
striker_effects.py reads those of the other classes that strike with the same rules.

The Rogue's tables (DeltaSim/Items.lua, DeltaSim/Catalog.lua) already hold what both can wear. This file reads the rest in
the pinned reference: the rates in its database, the numbers in its spells. A piece that is neither simulated, nor
without influence on the damage, nor listed as not counted stops the generation: nothing is left out in silence."""
import json,re
from pathlib import Path
from gear import root,src,wears
SCHOOL={1:'Physical',2:'Holy',4:'Fire',8:'Nature',16:'Frost',32:'Shadow',64:'Arcane'}
FRENCH=dict(Physical='',Holy=' du Sacré',Fire=' de feu',Nature=' de nature',Frost=' de givre',Shadow=' d’ombre',Arcane=' des arcanes')
raw=(src/'sim/core/spelldata/spells_auto_gen.go').read_text(encoding='utf8')
SPELLS={int(q.split(',')[0]):q for q in raw.split('\n\t{ID: ')[1:]}
def value(row,key):
    m=re.search(r'\b'+key+r': (-?[\d.]+)',row);return float(m[1]) if m else 0
def tidy(v):
    v=round(v,3);return int(v) if v==int(v) else v
def head(id):return SPELLS[id].split('Effects:')[0]
def effects(id):
    """The effects of a spell: (type, aura, its line)."""
    out=[]
    for line in SPELLS[id].splitlines():
        if 'SpellID:' in line:
            kind,aura=re.search(r'Type: dbcenums\.(\w+)',line),re.search(r'Aura: dbcenums\.(\w+)',line)
            out.append((kind[1] if kind else '',aura[1] if aura else '',line))
    return out
# Nothing in these changes the damage that a Warrior deals: control, protection, healing, speed on foot, mana, threat.
QUIET={'A_MECHANIC_IMMUNITY','A_MOD_STUN','A_MOD_ROOT','A_MOD_CONFUSE','A_DAMAGE_SHIELD','A_MOD_THREAT','A_MOD_SPEED_ALWAYS','A_MOD_INCREASE_SPEED','A_MOD_DECREASE_SPEED',
 'A_SCHOOL_ABSORB','A_PERIODIC_HEAL','A_MOD_STEALTH_DETECT','A_MOD_WATER_BREATHING','A_MOD_MECHANIC_RESISTANCE','A_MECHANIC_DURATION_MOD','A_FEATHER_FALL','A_MOD_RESISTANCE',
 'A_MOD_BLOCK_PERCENT','A_MOD_HEALING_DONE','A_MOD_DAMAGE_DONE','A_PROC_TRIGGER_DAMAGE','A_DAMAGE_IMMUNITY','A_MOD_SILENCE','A_MOD_POWER_COST_SCHOOL_PCT','A_MOD_SCALE','A_MOD_AUTOATTACK_RANGE',
 'A_MOD_POWER_REGEN','A_PERIODIC_DUMMY','A_MOD_PACIFY_SILENCE','A_MOD_SHAPESHIFT','A_ADD_PCT_MODIFIER','A_MOD_FLAT_SPELL_DAMAGE_VERSUS'}
QUIET_TYPES={'E_HEAL','E_DISPEL','E_DURABILITY_DAMAGE','E_CREATE_ITEM','E_POWER_DRAIN','E_CHARGE','E_HEAL_PCT'}
# Pieces read one by one: they only act when the wearer is struck, for a caster, on a kill, or out of a fight.
HARMLESS={1168,1204,3416,7747,9458,11861,11750,10844,12628,13375,13937,18082,18168,18825,18826,20130,22194,22196,208222,272591,272838,274608,274651,276743,278216,278229,286982,19341,
 12344,5443,7726,13955,18047,22268,21190,278258,18834,18854,209616,209619}
# Known and not counted: what the piece does is said instead.
MISSING={7717:'Tourbillon de 9 s sans attaquer · effet non compté',
 19169:'Renforce les sorts du groupe · effet non compté',
 278452:'Poids du devoir · la référence ne le simule pas'}
def damage(id):
    """What a triggered spell deals: a rule for the engine and its words."""
    rule,words=dict(kind='damage',school=SCHOOL[int(value(head(id),'School'))]),[]
    rule.update(magic=rule['school']!='Physical',canCrit=True)
    name=FRENCH[rule['school']]
    for kind,aura,line in effects(id):
        base,spread=value(line,'BasePoints'),value(line,'Variance')/2
        if kind in ('E_SCHOOL_DAMAGE','E_HEALTH_LEECH'):
            rule.update(min=tidy(base*(1-spread)),max=tidy(base*(1+spread)));words.append(f'{base:g} dégâts{name}')
        if aura in ('A_PERIODIC_DAMAGE','A_PERIODIC_LEECH'):
            period,lasts=value(line,'PeriodMs')/1000,value(head(id),'DurationMs')/1000
            rule['dot']=dict(tick=tidy(base),period=tidy(period),dur=tidy(lasts));words.append(f'{base:g} dégâts{name} toutes les {period:g} s pendant {lasts:g} s')
    return (rule,' + '.join(words)) if words else None
def armor(id):
    for kind,aura,line in effects(id):
        if aura=='A_MOD_ARMOR_NO_MODS' and value(line,'BasePoints')<0:
            n,lasts=-value(line,'BasePoints'),value(head(id),'DurationMs')/1000
            return dict(kind='armor',amount=tidy(n),stacks=1,dur=tidy(lasts),category='item'),f'−{n:g} armure de la cible pendant {lasts:g} s'
def rate(e):
    p=e['proc'];ppm=p.get('ppm')
    return (dict(ppm=ppm),f' · {ppm:g} déclenchements/min') if ppm else None
def known():
    """The pieces that the shared tables already describe."""
    text=(root/'DeltaSim/Items.lua').read_text(encoding='utf8')+(root/'DeltaSim/Catalog.lua').read_text(encoding='utf8')
    ids=set(map(int,re.findall(r'^    \[(\d+)\] = \{ name = ',text.split('  sets = {')[0],re.M)))|set(map(int,re.findall(r'^DeltaSimItems\.items\[(\d+)\] ?=',text,re.M)))
    info=re.search(r'^DeltaSimEffectInfo=.*$',text,re.M)[0]
    for name in ('out','missing'):ids|=set(map(int,re.findall(r'\[(\d+)\]=',re.search(r'\b'+name+r'=\{(.*?)\}',info)[1])))
    return ids|set(map(int,re.findall(r'^items\[(\d+)\]=',(root/'DeltaSim/Extras.lua').read_text(encoding='utf8'),re.M)))
def build(who='WARRIOR',special=None,asleep=None,unread=None,quieter=None,own=()):
    """The other classes give their own lists: special, the pieces read by hand; asleep, those that change nothing for them;
    unread, those that are not counted; quieter(type, aura, line), what an effect must be to change nothing; own, the pieces
    that the file of the class reads by their number."""
    special,asleep,unread=special or SPECIAL,asleep or HARMLESS,unread or MISSING
    db=json.loads((src/'assets/database/db.json').read_text(encoding='utf8'))
    have=known()
    rules,tips,unrated,harmless,missing,hamstring={},{},[],[],{},{}
    def add(id,rule,tip):rules[id],tips[id]=rule,tip
    for i in sorted(db['items'],key=lambda i:i['id']):
        id,found=i['id'],i.get('itemEffects') or []
        if not found or id in have or not wears(i,who) or id in own:continue
        if id in unread:missing[id]=unread[id];continue
        if id in special:add(id,dict(name=i['name'],**(special[id][0] if isinstance(special[id][0],dict) else dict(procs=special[id][0]))),special[id][1]);continue
        # Gloves and a necklace that make Hamstring cheaper: the engine reads the amount.
        if found[0]['buffId'] in (22778,24428):
            hamstring[id]=tidy(-value(effects(found[0]['buffId'])[0][2],'BasePoints')/10);harmless.append(id);continue
        weapon=i.get('type')==13 and i.get('weaponType') not in (5,7)
        procs,words=[],[]
        for e in found:
            spell=e['buffId']
            if spell not in SPELLS or 'proc' not in e or not weapon or id in asleep:continue
            taken=next((line for k,a,line in effects(spell) if a=='A_MOD_DAMAGE_TAKEN' and value(line,'BasePoints')>0),None)
            haste=next((line for k,a,line in effects(spell) if a=='A_MOD_MELEE_HASTE_3'),None)
            lasts=tidy(value(head(spell),'DurationMs')/1000)
            hit,worn=damage(spell),armor(spell)
            # The armor goes with the blow that lands: one roll for both.
            if hit and worn:hit[0]['wears']=dict(amount=worn[0]['amount'],dur=worn[0]['dur']);hit,worn=(hit[0],hit[1]+' + '+worn[1]),None
            here=[x for x in (hit,worn) if x]
            if taken:here.append((dict(kind='taken',amount=tidy(value(taken,'BasePoints')),stacks=int(value(head(spell),'MaxStack')) or 1,dur=lasts),'+1 dégât physique reçu par la cible et par cumul, 5 cumuls'))
            if haste:here.append((dict(kind='buff',stats={'haste' if who=='WARRIOR' else 'mhaste':tidy(value(haste,'BasePoints'))},dur=lasts),f"+{value(haste,'BasePoints'):g} % de vitesse d’attaque pendant {lasts:g} s"))
            power=who!='WARRIOR' and next((line for k,a,line in effects(spell) if a=='A_MOD_DAMAGE_DONE' and value(line,'BasePoints')>0),None)
            if power:here.append((dict(kind='buff',stats=dict(sp=tidy(value(power,'BasePoints'))),dur=lasts),f"+{value(power,'BasePoints'):g} dégâts des sorts pendant {lasts:g} s"))
            often=rate(e)
            for rule,text in here:
                rule=dict(spell=spell,label=i['name'],hears='weapon',icd=tidy(e['proc'].get('icdMs',0)/1000) if e['proc'].get('icdMs',0)>50 else None,**(often[0] if often else dict(rateKey=id)),**rule)
                procs.append({k:v for k,v in rule.items() if v is not None});words.append(text+(often[1] if often else ''))
            if here and not often:unrated.append(id)
        if procs:add(id,dict(name=i['name'],procs=procs),' + '.join(words));continue
        quiet=all(quieter(k,a,l) for e in found if e['buffId'] in SPELLS for k,a,l in effects(e['buffId'])) if quieter else all((a in QUIET or k in QUIET_TYPES or k in ('E_DUMMY','E_TRIGGER_SPELL','') or a=='A_DUMMY' or a=='A_MOD_DAMAGE_TAKEN' and value(l,'BasePoints')<0
                   or a=='A_MOD_ARMOR_NO_MODS' and value(l,'BasePoints')>0 or k=='E_ENERGIZE' and value(l,'Misc')!=1) for e in found if e['buffId'] in SPELLS for k,a,l in effects(e['buffId']))
        if id in asleep or quiet:harmless.append(id);continue
        use=next((e for e in found if 'onUse' in e),None)
        if use:
            spell,u=use['buffId'],use['onUse']
            data=dict(spell=spell,label=i['name'],cd=u['cooldownMs']/1000,category=u.get('categoryId'),categoryCd=max(0,u.get('categoryCooldownMs',0))/1000)
            power=next((l for k,a,l in effects(spell) if k=='E_ENERGIZE' and value(l,'Misc')==1),None)
            if power:
                n=value(power,'BasePoints')/10
                add(id,dict(name=i['name'],onUse=dict(custom='rage',rage=tidy(n),dur=0,**data)),f'+{n:g} points de rage');continue
            hit=damage(spell)
            if hit:
                rule,text=hit;low,high=rule.get('min',0),rule.get('max',0)
                use_=dict(custom='damage',damage=tidy((low+high)/2),width=tidy((high-low)/2),**data)
                if 'dot' in rule:use_.update(dot=rule['dot']['tick'],period=rule['dot']['period'],dur=rule['dot']['dur'])
                add(id,dict(name=i['name'],onUse=use_),text);continue
        raise ValueError(('A piece to read',who,id,i['name'],[(e['buffId'],e.get('buffName')) for e in found]))
    # Its direct damage, 42 of fire and 14 of frost, is only in the text of the piece (items_weapons.go).
    if 6909 in rules:rules[6909]['procs'][0].update(min=56,max=56);tips[6909]='56 dégâts + '+tips[6909]
    return dict(effects=rules,tips=tips,unrated=unrated,harmless=harmless,missing=missing,hamstring=hamstring)
ANY=dict(mhWhite=True,mhSpecial=True,ohWhite=True,ohSpecial=True)
# Hand written in the reference (items_party.go, items_weapons.go, items_blackblade_of_shahram.go): Darkspear, Claymore of Two
# Moons; Blade of Hanna, that counts the swings of the main hand, the avoided ones too; Blackblade of Shahram, whose spirit casts
# one of six spells a second or two after the blow.
SPECIAL={
 12802:([dict(spell=16939,label='Darkspear',hears=ANY,chance=.05,icd=60,kind='buff',stats=dict(crit=4),dur=20)],'+4 % critique pendant 20 s · 5 % par coup, recharge 60 s'),
 280080:([dict(spell=1319378,label='Waxing Moon',hears=ANY,ppm=.975,kind='damage',school='Arcane',magic=True,canCrit=True,min=189,max=189),
          dict(spell=1319382,label='Waning Moon',hears=ANY,ppm=.975,kind='buff',stats=dict(str=40),dur=10)],'189 dégâts des arcanes ou +40 Force pendant 10 s · 1.95 déclenchements/min'),
 2801:([dict(spell=1325508,label='Blade of Hanna',hears='weapon',chance=1,kind='form',stacks=30,damage=490,stats=dict(str=20,agi=20,int=20,spi=20),dur=20)],
  'tous les 30 coups : 490 dégâts, puis +20 à toutes les caractéristiques pendant 20 s'),
 12592:([dict(spell=16602,label='Blackblade of Shahram',hears='weapon',ppm=1,kind='shahram')],
  'un sort de Shahram au hasard, dont 125 dégâts de feu, +50 à toutes les caractéristiques 20 s ou +30 % de vitesse d’attaque 8 s · 1 déclenchements/min'),
}
WHITE=dict(mhWhite=True,ohWhite=True)
# Sets, by number of pieces (sim/common/forever/items_sets.go, sim/warrior/items.go). `mods` change a technique.
SETS={
 1:('The Gladiator',{4:dict(procs=[dict(spell=1301124,label='Roar of the Crowd',hears=ANY,chance=.072,kind='buff',stats=dict(haste=5),dur=10)])}),
 123:('Bloodmail Regalia',{3:dict(procs=[dict(spell=1299739,label='Bloodmail',hears=WHITE,chance=.107,kind='damage',school='Physical',magic=False,canCrit=False,dot=dict(tick=7,period=1,dur=10))])}),
 189:('Battlegear of Valor',{5:dict(procs=[dict(spell=450589,label="Warrior's Resolve",hears=WHITE,ppm=1,kind='rage',amount=10)])}),
 1778:('Battlegear of Heroism',{4:dict(procs=[dict(spell=450589,label="Warrior's Resolve",hears=WHITE,ppm=1,kind='rage',amount=10)])}),
 474:("Vindicator's Battlegear",{5:dict(mods=[dict(kind='cost',value=-3,spells=['Whirlwind'])])}),
 496:("Conqueror's Battlegear",{3:dict(mods=[dict(kind='costPct',value=-35,spells=['BattleShout'])])}),
 523:("Dreadnaught's Battlegear",{6:dict(mods=[dict(kind='hit',value=5,spells=['HeroicStrike','SunderArmor'])])}),
 2102:('Battlegear of Glory',{5:dict(mods=[dict(kind='cooldown',value=-30,spells=['Bloodrage'])])}),
}
# Thresholds that count and that the engine leaves out, in words.
SET_MISSING={163:{4:'Dégâts du Sacré par coup non comptés'},261:{4:'Esprit d’Eskhandar non compté'}}
# Attack power against one kind of creature: Battlegear of Glory (sim/warrior/items.go), Defias Leather and Chain of the
# Scarlet Crusade (items_sets.go). Humanoids are 6, the undead 8. Spirit of Eskhandar is in ManaProfiles.lua.
SET_VERSUS={2102:{4:{6:36}},161:{3:{6:15}},163:{3:{8:30}}}
# Two per cent more damage against the undead, from three pieces.
SLAYER=[533,534,535,536]
# Sets without any plain number, read one by one: modelled by the shared rules (Volcanic Armor, Rider of the
# Plaguelands, Spider's Kiss, Defias Leather, Teachings of the Furbolgs, Defias Enforcer's Garb), or nothing that changes a Warrior's damage: speed on foot, defense, mana, resistances, Intercept, spells.
# Two more only help a tailor or a leatherworker, which nobody can read from the outside: they stay named as not counted.
SET_READ=[65,141,161,2071,2130,2136,241,441,443,444,490,492,495,2132,2133,2134,2135]
SET_CRAFT=[421,442]
def whole(stats,path):
    """The statistics of the sets, with an empty row for those that are known by another way. Without a row, the profile
    says that the bonus is not simulated (ManaProfiles.lua)."""
    for id in (*SETS,*SET_MISSING,*SLAYER,*SET_READ):stats.setdefault(id,{})
    left=[id for id in map(int,json.loads((root/path).read_text(encoding='utf8'))) if id not in stats and id not in SET_CRAFT]
    if left:raise ValueError(('Sets of the Warrior to read',left))
    return stats
def lines(lua):
    """The assignments of the class module (tools/gear_modules.py)."""
    found=build()
    sets={id:dict(name=name,bonuses={n:dict(procs=b.get('procs',[]),mods=b.get('mods',[])) for n,b in steps.items()}) for id,(name,steps) in SETS.items()}
    return ['module.%s=%s'%(k,lua(v)) for k,v in dict(found,setEffects=sets,setMissing=SET_MISSING,setVersus=SET_VERSUS,slayer=SLAYER).items()]
