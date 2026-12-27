"""WoWSims Forever itself, asked for a Priest who fights below level 60, of the Shadow or with Smite: the fights that tests/low_casters.py --class PRIEST plays again.

    python tools/below60/priest.py --make <empty folder>     tests/low_priest_refs.json again (casters.py says the rest)
    python tools/below60/priest.py --make <folder> --trace 12 7 Casting
    python tests/low_casters.py --class PRIEST --detail       the same fights here, technique by technique"""
import json,sys
import casters
from casters import changes,every,no,remains,spell,List
NAME='Priest'
CHANGES=changes(NAME,{
 # What he casts on himself before a fight has his rank. The two prayers of level 60 are the blessing of one person there.
 'sim/core/buffs/buffs_auto_gen.go':[('var powerWordFortitudeSpell = spelldata.MustFind(10938)','var powerWordFortitudeSpell = spelldata.Ranked(1243, 1244, 1245, 2791, 10937, 10938).Highest()'),
  ('var prayerOfSpiritSpell = spelldata.MustFind(27681)','var prayerOfSpiritSpell = spelldata.Ranked(14752, 14818, 14819, 27841).Highest()')]})
GIVEN=dict(mindFlay='mindFlay',vampiricEmbrace='vampiricEmbrace',penance='penance') # the talent that teaches each
def extra(ids):return {}
def said(text,ids):
    """Nobody knows Divine Spirit before level 30."""
    q=json.loads(text)
    if 'divineSpirit' not in ids:q['raidBuffs'].pop('prayerOfSpirit',None)
    return json.dumps(q)
def rotation(ids,style,armed,finishing,talents,options,ranks,level):
    """The list of PriestCombat.lua below level 60. ids: the spell of each word at its last rank."""
    def know(word):return ids.get(word) if word not in GIVEN or GIVEN[word] in talents else None
    out=List(armed,finishing);plague=not options['noPlague'] if 'noPlague' in options else 'devouringContagion' in talents
    for word,least,yes in (('shadowWordPain',9,not options.get('noPain')),('devouringPlague',12,plague)):
        if know(word) and yes:out.cast(know(word),every(no({'dotIsActive':spell(know(word))}),remains('OpGt',least)))
    if not options.get('noBlast'):out.cast(know('mindBlast'))
    if options.get('noDeath')==False:out.cast(know('shadowWordDeath'))
    if options.get('embrace'):out.cast(know('vampiricEmbrace'))
    if style=='smite':
        out.cast(know('starshards')) # another people does not know it, and the reference leaves the line out
        if options.get('penance',True):out.cast(know('penance'))
        if know('holyFire') and not options.get('noFire'):out.cast(know('holyFire'),every(no({'dotIsActive':spell(know('holyFire'))}),remains('OpGt',9)))
    if know('mindFlay') and style!='smite':out.channel(know('mindFlay'))
    else:out.cast(know('smite'))
    out.wand([know('mindBlast')] if not options.get('noBlast') else [])
    return out.text()

def fights():
    out=[]
    def add(kind,level,seed,tree='shadow',way=None,above=0,seconds=20,options={},**more):
        out.append(dict(kind=kind,level=level,seed=seed,tree=tree,way=way,foe=level+above,seconds=seconds,spread=5,options=options,**more))
    # The beta: one creature of his level, about twenty seconds, the talents of real Shadow Priests.
    for level in (10,20,30,40,50):
        for seed in range(1,7):add('alone',level,seed)
        for seed in (7,8):add('long',level,seed,seconds=40,above=1+(level//10+seed)%3)
    for level in (12,15,18,23,26,34,36,38,42,44,47,54,58):
        for j in range(2):add('alone',level,9+j,above=(level+j)%4-1 if level%2 else 0)
    # One player in three has his talents five levels early.
    for level in (22,35,37,38):add('ahead',level,44,ahead=5)
    # The road that the addon advises.
    for level in (16,24,33,42,52):
        for seed in (11,12):add('road',level,seed,way='road')
    # The wand has another share than the one of the beta: none, or most of the fight. Then it does all the work once the mana is gone.
    for level in (10,20,30,40,50):add('spells',level,13,options=dict(finishing=0));add('finishing',level,14,options=dict(finishing=14))
    for level in (14,26,35,45,55):add('dry',level,15,seconds=90,bare=True)
    add('skill',20,16,lack=9);add('skill',40,16,options=dict(finishing=8),lack=30,above=3)
    # Other habits, creatures of other levels, ranks that he has not bought.
    for level in (22,34,46,57):add('all',level,17,options=dict(noDeath=False,noPlague=False,embrace=True),above=level%3)
    for level in (24,37,52):add('plain',level,18,options=dict(noPlague=True,noBlast=True));add('plain',level,19,options=dict(noPain=True))
    for above in (-5,-3,-1,1,2,3):add('creature',35,20+above,above=above);add('creature',25,30+above,above=above,seconds=40)
    add('ranks',34,40,missing=[8105,2767,17311]);add('ranks',50,41,missing=[10893,10945,17313,14819]);add('ranks',26,42,missing=[992,8103,15407])
    # With Smite: nobody levels so in the public reports, the talents are those that the addon advises.
    smite=dict(tree='smite',role='smite')
    for level in (10,20,30,40,50):
        for seed in range(1,5):add('alone',level,seed,**smite)
        add('long',level,7,seconds=40,above=1+level//10%3,**smite);add('spells',level,13,options=dict(finishing=0),**smite)
    for level in (12,15,18,23,26,34,36,38,42,44,47,54,58):add('alone',level,9,above=level%4-1 if level%2 else 0,**smite)
    for level in (26,37):add('ahead',level,44,ahead=5,**smite)
    for level in (16,24,33,42,52):add('road',level,11,way='road',**smite)
    for level in (14,35,55):add('dry',level,15,seconds=90,bare=True,**smite)
    for level in (22,34,46,57):add('all',level,17,options=dict(noDeath=False,noPlague=False),above=level%3,**smite)
    add('plain',37,18,options=dict(penance=False,noFire=True),**smite)
    for above in (-3,1,3):add('creature',35,20+above,above=above,**smite)
    add('ranks',34,40,missing=[8105,2767,1004,15263],**smite);add('ranks',50,41,missing=[10893,10945,1240721,15266],**smite)
    return out

NAMES=dict(mindBlast='Mind Blast',shadowWordDeath='Shadow Word: Death',smite='Smite',shadowWordPain='Shadow Word: Pain',devouringPlague='Devouring Plague',mindFlay='Mind Flay',vampiricEmbrace='Vampiric Embrace',
    starshards='Starshards',holyFire='Holy Fire',penance='Penance')
FIRED=('402284','1240727','1240730') # the bolts of Penance: a spell of their own, that nobody casts
def names(vm):
    out={'5019/1':'Shoot','1260198':'Touch of the Grave',**{i:'Penance' for i in FIRED}}
    for word,name in NAMES.items():
        for q in vm.globals().DeltaSimCasterRanks[word].values():out[str(q[1])]=out[str(q[1])+'/1']=name
    return out
if __name__=='__main__':casters.main(sys.modules[__name__])
