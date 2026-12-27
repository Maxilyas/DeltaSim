"""What only the Druid who fights as a cat or as a bear has in his module (tools/gear_modules.py): the paw of each weapon, the pieces that
he cannot use in a form, and the plain statistics of the sets that he can wear, as tools/cat_bench.go measured them
(RS_SETS=1).

What a weapon or a trinket does is in the shared tables. What the sets change in his own techniques is in
DeltaSim/DruidCat.lua."""
import json,math,re,struct
from gear import root,src,wears
def single(x):return struct.unpack('f',struct.pack('f',x))[0]
def paw(dps,speed=1):
    """The lowest and the highest blow of a paw (sim/druid/forms.go, feralWeapon): what the tables of the game give the weapon a
    second, before any rounding, times 0.8 and 1.2, in single precision as there. A stone or an enchant comes on top. speed: 2.5 for a
    bear."""
    mean=single(single(dps)*single(speed*1000));mean=single(mean*single(.001))
    half=single(single(.4)/2)
    low,high=single(mean*single(1-half)),single(mean*single(1+half))
    return max(1,math.floor(low)),max(1,math.floor(high+.5))
def paws(items):
    """{weapon: the lowest and the highest blow of a bear, then those of a cat, three digits each}, then the same for the few that a
    suffix for casters makes weaker."""
    plain,caster={},{}
    for i in items:
        if i.get('type')!=13 or i.get('weaponType') in (5,7) or not wears(i,'DRUID'):continue
        row=i['scalingOptions']['0']
        for out,one in ((plain,row),(caster,row.get('reducedCasterWeaponDamage'))):
            if one and one.get('unroundedDps'):
                (low,high),(least,most)=paw(one['unroundedDps']),paw(one['unroundedDps'],2.5);out[i['id']]=(least*1000+most)*10**6+low*1000+high
    return plain,caster
EXPLOSIVE=5
ATTRIBUTES=re.compile(r'Attr: \[17\]uint32\{0: (0x[0-9a-f]+)')
def barred(items,drinks):
    """Pieces, explosives and the Juju that he cannot use in a form (Attributes 0x10000, sim/core/shapeshift.go). A cooldown never
    makes him leave his. Scrolls and elixirs hold the same word, but he drinks those before a fight."""
    raw=(src/'sim/core/spelldata/spells_auto_gen.go').read_text(encoding='utf8')
    spells={int(q.split(',')[0]):q.split('Effects:')[0] for q in raw.split('\n\t{ID: ')[1:]}
    def held(id):
        found=ATTRIBUTES.search(spells.get(id,''))
        return found and int(found[1],16)&0x10000
    return {i['id']:True for i in [i for i in items if wears(i,'DRUID')]+[i for i in drinks if i.get('type')==EXPLOSIVE or i['id']==12450] if any(e.get('onUse') and held(e['buffId']) for e in i.get('itemEffects') or ())}
WORDS=dict(StatStrength='str',StatAgility='agi',StatStamina='sta',StatIntellect='int',StatSpirit='spi',StatMP5='mp5',StatAttackPower='ap',StatSpellDamage='sp',
    StatHitRating='hr',StatCritRating='cr',StatExpertiseRating='er',PseudoStatMeleeHitPercent='hit',PseudoStatSpellHitPercent='sh',PseudoStatMeleeCritPercent='crit',
    PseudoStatSpellCritPercent='sc',PseudoStatExpertisePercent='exp',PseudoStatMeleeSpeedMultiplier='speed')
# Sets whose effect stands elsewhere, or that change nothing in his fights. The first line is in the shared rules (Items.lua), the
# second in DruidCat.lua. The others: resistances, defense, speed on foot, an aura to look at, healing, spells that he never casts.
READ=(65,141,142,161,184,185,2071,2130,2136,
      494,1667,2115,
      122,241,441,492,493,521,2112,2113,2114,2132,2134)
# Two sets only help a leatherworker or a tailor: nobody can read that from outside, and the profile says that it is not counted.
CRAFT=(421,442)
# A set for casters, which a cat never feeds.
IDLE=(181,182,183,479)
def tidy(v):
    v=round(v,6);return int(v) if v==int(v) else v
def sets(items):
    """{set: {pieces: statistics}}, without what a statistic already gives: Strength two attack power, Agility one in his form
    and critical strikes, Intelligence mana and critical strikes of spells, a rating its percentages."""
    places={}
    for i in items:
        if i.get('setId') and wears(i,'DRUID'):places.setdefault(i['setId'],set()).add(i['type'])
    out={}
    for id,steps in json.loads((root/'tests/cat_sets.json').read_text(encoding='utf8')).items():
        id=int(id)
        if id not in places:continue
        # Two rings, two trinkets.
        most=sum(2 if t in (11,12) else 1 for t in places[id])
        rows={}
        for pieces,raw in steps.items():
            row={WORDS[k]:v for k,v in raw.items() if k in WORDS}
            if 'speed' in row:row['speed']*=100
            if 'ap' in row:row['ap']-=2*row.get('str',0)+row.get('agi',0)
            if 'crit' in row:row['crit']-=.05*row.get('agi',0)
            if 'sc' in row:row['sc']-=.0167*row.get('int',0)
            for rating,per,keys in (('hr',10,('hit','sh')),('cr',14,('crit','sc')),('er',10,('exp',))):
                if rating in row:
                    for k in keys:row[k]=row.get(k,0)-row[rating]/per
            row={k:tidy(v) for k,v in row.items() if abs(v)>1e-6}
            if row and int(pieces)<=most:rows[int(pieces)]=row
        if rows or id in READ or id in IDLE:out[id]=rows
        elif id not in CRAFT and any(int(n)<=most for n in steps):raise ValueError(('A set of the Druid to read',id,steps))
    for id in READ:
        if id in places:out.setdefault(id,{})
    return out
def lines(lua):
    """The assignments of the class module."""
    data=json.loads((src/'assets/database/db.json').read_text(encoding='utf8'));items=data['items']
    plain,caster=paws(items)
    assert plain[1613]%10**6==26040,'the staff that the tests of the reference strike with (imbue_test.go)'
    return ['module.paws='+lua(plain),'module.casterPaws='+lua(caster),'module.barred='+lua(barred(items,data['consumables'])),'module.sets='+lua(sets(items))]
