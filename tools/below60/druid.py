"""WoWSims Forever itself, asked for a balance Druid below level 60: the fights that tests/low_casters.py --class DRUID plays again.

    python tools/below60/druid.py --make <empty folder>     tests/low_druid_refs.json again (casters.py says the rest)
    python tools/below60/druid.py --make <folder> --trace 12 7 Casting
    python tests/low_casters.py --class DRUID --detail       the same fights here, technique by technique"""
import sys
import casters
from casters import aura,changes,compare,either,every,no,remains,spell,List
NAME='Druid'
CHANGES=changes(NAME,{
 # What he casts on himself before a fight has his rank. Omen of Clarity is taught at level 20.
 'sim/core/buffs/buffs_auto_gen.go':[('var markOfTheWildSpell = spelldata.MustFind(9885)','var markOfTheWildSpell = spelldata.Ranked(1126, 5232, 6756, 5234, 8907, 9884, 9885).Highest()')],
 'sim/druid/omen_of_clarity.go':[('	roll := func(sim *core.Simulation, spell *core.Spell) bool {\n','	roll := func(sim *core.Simulation, spell *core.Spell) bool {\n		if core.CharacterLevel < 20 {\n			return false\n		}\n')]})
ECLIPSE=408255
def extra(ids):return {}
def rotation(ids,style,armed,finishing,talents,options,ranks,level):
    """The list of DruidCombat.lua below level 60. ids: the spell of each word at its last rank."""
    out=List(False,0);know=ids.get
    if know('moonfire') and not options.get('noMoonfire'):out.cast(know('moonfire'),every(no({'dotIsActive':spell(know('moonfire'))}),remains('OpGt',8)))
    if know('insectSwarm') and 'insectSwarm' in talents and not options.get('noSwarm'):out.cast(know('insectSwarm'),every(no({'dotIsActive':spell(know('insectSwarm'))}),remains('OpGt',8)))
    # Without Eclipse there is nothing to wait for.
    if know('starfire') and 'eclipse' not in talents and not options.get('noStarfire'):out.cast(know('starfire'))
    elif know('starfire') and not options.get('noStarfire'):
        # Two charges and more while a Starfire is on its way, one otherwise; a Wrath under way that cannot miss will leave two.
        lit=dict(auraId={'spellId':ECLIPSE},includeReactionTime=True);running={'spellIsCasting':spell(know('starfire'))};sure=every({'spellIsHitCapped':spell(know('wrath'))},{'spellIsCasting':spell(know('wrath'))})
        out.cast(know('starfire'),either(every(running,compare('OpGe',{'auraNumStacks':lit},'2')),every(no(running),{'auraIsActive':lit}),sure))
    out.cast(know('wrath'))
    return out.text()

def fights():
    out=[]
    def add(kind,level,seed,tree='balance',way=None,above=0,seconds=20,options={},**more):
        out.append(dict(kind=kind,level=level,seed=seed,tree=tree,way=way,foe=level+above,seconds=seconds,spread=5,options=options,**more))
    # The beta: one creature of his level, about twenty seconds, the talents of real balance Druids.
    for level in (10,20,30,40,50):
        for seed in range(1,7):add('alone',level,seed)
        for seed in (7,8):add('long',level,seed,seconds=40,above=1+(level//10+seed)%3)
    for level in (5,8,12,15,18,23,26,34,36,38,42,44,47,54,58):
        for j in range(2):add('alone',level,9+j,above=(level+j)%4-1 if level%2 else 0)
    # One player in three has his talents five levels early.
    for level in (21,27,36,37):add('ahead',level,44,ahead=5)
    for level in (16,24,33,42,52):
        for seed in (11,12):add('alone',level,seed)
    # Longer than his mana, without a piece.
    for level in (14,26,35,45,55):add('dry',level,15,seconds=90,bare=True)
    # Other habits, creatures of other levels, ranks that he has not bought.
    for level in (13,24,37,52):add('plain',level,18,options=dict(noMoonfire=True));add('plain',level,19,options=dict(noSwarm=True,noStarfire=True))
    for above in (-5,-3,-1,1,2,3):add('creature',35,20+above,above=above);add('creature',25,30+above,above=above,seconds=40)
    add('ranks',34,40,missing=[8928,5180,8950]);add('ranks',50,41,missing=[9833,8905,24976,9875]);add('ranks',26,42,missing=[8926,5179])
    return out

NAMES=dict(wrath='Wrath',starfire='Starfire',moonfire='Moonfire',insectSwarm='Insect Swarm')
def names(vm):
    out={'1260198':'Touch of the Grave'}
    for word,name in NAMES.items():
        for q in vm.globals().DeltaSimCasterRanks[word].values():out[str(q[1])]=out[str(q[1])+'/1']=name
    return out
if __name__=='__main__':casters.main(sys.modules[__name__])
