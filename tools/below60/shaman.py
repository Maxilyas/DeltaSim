"""WoWSims Forever itself, asked for an elemental Shaman below level 60: the fights that tests/low_casters.py --class SHAMAN plays again.

    python tools/below60/shaman.py --make <empty folder>     tests/low_shaman_refs.json again (casters.py says the rest)
    python tools/below60/shaman.py --make <folder> --trace 12 7 Casting
    python tests/low_casters.py --class SHAMAN --detail       the same fights here, technique by technique"""
import sys
import casters
from casters import changes,compare,either,every,no,remains,spell,List
NAME='Shaman'
CHANGES=changes(NAME)
def extra(ids):return {}
def rotation(ids,style,armed,finishing,talents,options,ranks,level):
    """The list of ShamanCombat.lua below level 60. ids: the spell of each word at its last rank."""
    out=List(False,0);know=ids.get;flame=not options.get('noFlame') and know('flameShock')
    if flame:out.cast(flame,every(no({'dotIsActive':spell(flame)}),remains('OpGt',6)))
    if level<30 and know('searingTotem') and not options.get('noFireTotem'):
        out.cast(know('searingTotem'),every(compare('OpEq',{'totemRemainingTime':{'totemType':'Fire','includeReactionTime':True}},'0'),remains('OpGt',8)))
    if level<30 and know('earthShock') and not options.get('noEarth'):
        wait='%gms'%(6000-200*talents.get('reverberation',0)) # the cooldown that the two shocks share
        out.cast(know('earthShock'),either(compare('OpGe',{'dotRemainingTime':spell(flame)},wait),remains('OpLe',6)) if flame else None)
    if know('chainLightning') and not options.get('noChain'):out.cast(know('chainLightning'))
    out.cast(know('lightningBolt'))
    return out.text()

def fights():
    out=[]
    def add(kind,level,seed,tree='elemental',way=None,above=0,seconds=20,options={},**more):
        out.append(dict(kind=kind,level=level,seed=seed,tree=tree,way=way,foe=level+above,seconds=seconds,spread=5,options=options,**more))
    # The beta: one creature of his level, about twenty seconds, the talents of real elemental Shamans.
    for level in (10,20,30,40,50):
        for seed in range(1,7):add('alone',level,seed)
        for seed in (7,8):add('long',level,seed,seconds=40,above=1+(level//10+seed)%3)
    for level in (5,8,12,15,18,23,26,34,36,38,42,44,47,54,58):
        for j in range(2):add('alone',level,9+j,above=(level+j)%4-1 if level%2 else 0)
    # One player in three has his talents five levels early.
    for level in (22,30,36):add('ahead',level,44,ahead=5)
    # The road that the addon advises.
    for level in (16,24,33,42,52):
        for seed in (11,12):add('road',level,seed,way='road')
    # Longer than his mana, without a piece.
    for level in (14,26,35,45,55):add('dry',level,15,seconds=90,bare=True)
    # Other habits, creatures of other levels, ranks that he has not bought.
    for level in (13,24,37,52):add('plain',level,18,options=dict(noFlame=True));add('plain',level,19,options=dict(noChain=True,noEarth=True,noFireTotem=True))
    for above in (-5,-3,-1,1,2,3):add('creature',35,20+above,above=above);add('creature',25,30+above,above=above,seconds=40)
    add('ranks',34,40,missing=[6041,8053,421]);add('ranks',50,41,missing=[15207,10392,2860]);add('ranks',26,42,missing=[943,8046,6363])
    return out

NAMES=dict(lightningBolt='Lightning Bolt',chainLightning='Chain Lightning',flameShock='Flame Shock',earthShock='Earth Shock',searingTotem='Searing Totem',searingAttack='Searing Totem')
def names(vm):
    out={'1260198':'Touch of the Grave'}
    for word,name in NAMES.items():
        for q in vm.globals().DeltaSimCasterRanks[word].values():
            out[str(q[1])]=out[str(q[1])+'/1']=name
            if word in('lightningBolt','chainLightning'):out[str(q[1])+'/6']=name+' overload'
    return out
if __name__=='__main__':casters.main(sys.modules[__name__])
