"""What the pieces of the other classes that strike do beyond their statistics: two-handed weapons, staves, mail, plate, their
own pieces. The Paladin, the Hunter, the Shaman and the Druid, read with the rules of the Warrior (warrior_effects.py). What
changes with a bar of mana: spell power, mana gained and cheaper spells count.

As for him, a piece that nobody has read stops the generation. gear_modules.py writes the rows in the module of the class,
ManaProfiles.lua loads them beside the tables that every class shares."""
from warrior_effects import *
# Two schools at once: what strengthens the Holy damage of a Paladin strengthens it too.
SCHOOL.update({6:'Holy',10:'Holy'})
LOUD={'A_MOD_DAMAGE_DONE','A_MOD_POWER_COST_SCHOOL_PCT','A_MOD_SPELL_CRIT_CHANCE'}
def quieter(kind,aura,line):
    """Does this effect change nothing for somebody who strikes and has mana?"""
    if aura in LOUD or kind=='E_ENERGIZE' and value(line,'Misc') in (0,1):return False
    return (aura in QUIET or kind in QUIET_TYPES or kind in ('E_DUMMY','E_TRIGGER_SPELL','') or aura=='A_DUMMY' or aura=='A_MOD_DAMAGE_TAKEN' and value(line,'BasePoints')<0
        or aura=='A_MOD_ARMOR_NO_MODS' and value(line,'BasePoints')>0)
# They only act when the wearer is struck, blocks or kills, or out of a fight. Those of the Warrior, without what mana or a
# spell wakes up.
ASLEEP=(HARMLESS-{12344,13937,22194,278229,10844,11750,18082})|{274651}
THRIFT='Sorts 1 % moins chers'
UNREAD={k:v for k,v in MISSING.items() if k!=19169}
# A spell that hurts wakes these staves. A blow does not, and nobody here lives on his spells.
STAVES={10844:'Vol de vie à un sort nuisible · effet non compté',11750:'70 dégâts de feu à un sort nuisible · effet non compté',18082:'Invocation à un sort nuisible · effet non compté',
 278229:'98 dégâts d’ombre à un sort nuisible · effet non compté'}
def both(**rule):return dict(procs=[dict(hears='both',**rule)])
SPECIAL_ALL={**SPECIAL,
 # Every blow and every shot that lands (items_armor.go). What it takes from the target, that the reference gives no mana, is left out.
 22194:(both(spell=29471,label='Black Grasp of the Destroyer',chance=1,kind='mana',amount=8),'+8 mana à chaque coup réussi'),
 # The target takes more from the spells of everybody, a Paladin's first (stat_bonus_procs_auto_gen.go). No defense: it always lands.
 19169:(dict(procs=[dict(spell=23605,label='Spell Vulnerability',hears='weapon',ppm=2,kind='frail',times=1.15,dur=5)]),'la cible subit 15 % de dégâts des sorts en plus pendant 5 s · 2 déclenchements/min'),
}
def use(spell,label,cd,**rest):return dict(onUse=dict(spell=spell,label=label,cd=cd,**rest))
HEADMASTER=(use(18264,"Headmaster's Charge",600,stats=dict(int=20),dur=900,category=0,categoryCd=0),'+20 Intelligence pendant 15 min')
INSIGNIA={18864,209614,18846,18856,209611,209626,18845,209625,18853,18863,209617,209624}
CLASSES=dict(
 PALADIN=dict(
  # Librams and gloves that PaladinCombat.lua reads by their number. The one of Fervor is in the shared table.
  own={23203,16410,16471,23274,249397,249442,272434,272435,278278,279248,278238},
  # A stun, a purification, a heal, a shield, the length of a seal or of a Repentance: nothing of his fights.
  asleep=INSIGNIA|{19588,22400,22401,22402,23006,23201,228175,272436,279247,272719,272780,274227,274236,273329,273363,274250,274256},
  special={
   19952:(use(24498,"Gri'lek's Charm of Valor",180,stats=dict(sc=10),dur=15,category=1141,categoryCd=20),'+10 % de critique des sorts pendant 15 s'),
   20512:(use(24865,'Sanctified Orb',300,custom='mana',mana=340,spread=.125,dur=0),'Rend 340 points de mana'),
  },
  # The reference lets both weapons of the quests of the class sleep.
  unread={6953:'49 dégâts du Sacré, 2,2 fois par minute · la référence ne le simule pas',267369:'49 dégâts du Sacré, 2,25 fois par minute · la référence ne le simule pas'}),
 HUNTER=dict(
  own={16403,16530,16463,16571,22862,23279,272495,272536,272715,272772,18355,226883,278238},
  asleep=INSIGNIA|{19621,226886,226887,226881,10844,11750,18082,278229},
  special={13937:HEADMASTER,
   19336:(use(23721,'Arcane Infused Gem',120,custom='infused',dur=10,category=1141,categoryCd=10),'200 dégâts des arcanes autour de la cible au prochain Tir des arcanes, dans les 10 s'),
   19953:(use(24531,"Renataki's Charm of Beasts",180,custom='refocus',dur=0,category=1141,categoryCd=10),'Visée, Flèches multiples, Salve et Tir des arcanes sont de nouveau prêts')},
  unread={19991:'Regard diabolique · la référence ne le simule pas',19992:'Prochain coup du familier gratuit · la référence ne le simule pas'}),
 # The Shaman who strikes. His file reads the totems of the ranged slot, the claws and the pieces that change a shock, a bolt or
 # a totem (own). The others help a heal, a Ghost Wolf or a shield that nobody touches.
 SHAMAN=dict(
  own={22395,23199,228176,272432,272433,278963,23200,249398,263412,280604,280607,278440,19609,19344,278238,11750,278229},
  asleep=INSIGNIA|{280605,16518,16573,22857,272484,272538,272609,273336,273344,273355,274176,274183,274192,274198,274206,274217,19956,22345,22396,23005,249443,272431,279249,266151,266153},
  special={13937:HEADMASTER},against=True,
  unread={20503:'Un Totem Fontaine de mana de plus · effet non compté'}),
 # The cat. His file reads the idols and the helm that change what he does in form, and says which effects of a weapon a paw
 # wakes. The others help a spell, a heal or a bear.
 DRUID=dict(
  own={8345,22397,220606,263411,272427,278969,19340,249396},
  asleep=INSIGNIA|{16397,16448,16496,16555,22863,23280,272464,272520,272614,272709,272757,273368,273377,273382,273391,273399,273411,273419,19613,19955,22398,22399,22458,23004,23197,23198,
   249441,266151,266153,272428,272429,272430,278460,279250,279251},
  special={13937:HEADMASTER},
  unread={278238:THRIFT+' · effet non compté'}),
)
def against(who):
    """The effects of pieces that are stronger against some creatures: {spell: times, kinds, families}. The reference writes them
    beside the spell (VersusBonus). The shared rows leave them out, but for a few."""
    db,seen,out=json.loads((src/'assets/database/db.json').read_text(encoding='utf8')),set(),{}
    def reach(spell):
        if spell in seen or spell not in SPELLS:return
        seen.add(spell)
        for ids in re.findall(r'TriggerID: (\d+)',SPELLS[spell])+re.findall(r'RefIDs: \[\]int32\{([\d, ]*)\}',SPELLS[spell]):
            for q in ids.split(','):
                if q.strip():reach(int(q))
    for i in db['items']:
        if wears(i,who):
            for e in i.get('itemEffects') or []:reach(e['buffId'])
    for spell in sorted(seen):
        m=re.search(r'override: VersusBonus x([\d.]+)',SPELLS[spell])
        if m:out[spell]=dict(times=tidy(float(m[1])),**{word:{int(n):True for n in q[1].split(',')} for word,key in (('mobs','VersusMobTypes'),('families','VersusFamilies')) for q in [re.search(key+r': \[\]int32\{([\d, ]+)\}',SPELLS[spell])] if q})
    return out
def lines(who,lua):
    """The assignments of the module of this class (gear_modules.py)."""
    c=CLASSES[who]
    found=build(who,special={**SPECIAL_ALL,**c['special']},asleep=ASLEEP|c['asleep'],unread={k:v for k,v in {**UNREAD,**(STAVES if who!='HUNTER' else {}),**c['unread']}.items() if k not in c['own']},quieter=quieter,own=c['own'])
    del found['hamstring']
    if c.get('against'):found['against']=against(who)
    return ['module.%s=%s'%(k,lua(v)) for k,v in found.items()]
