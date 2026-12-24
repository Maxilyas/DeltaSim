"""WoWSims Forever itself, asked for a Warlock below level 60: the fights that tests/low_casters.py --class WARLOCK plays again.

    python tools/below60/warlock.py --make <empty folder>     tests/low_warlock_refs.json again (casters.py says the rest)
    python tools/below60/warlock.py --make <folder> --trace 12 7 Casting
    python tests/low_casters.py --class WARLOCK --detail      the same fights here, technique by technique"""
import sys
import casters
from casters import aura,changes,compare,either,every,no,remains,spell,List
NAME='Warlock'
CHANGES=changes(NAME,{
 # Life Tap, Firebolt and Lash of Pain are asked by the spell of level 60: the last rank of this level.
 'sim/warlock/lifetap.go':[('spellData.LifeTap.ByID(11689)','spellData.LifeTap.Highest()')],
 'sim/core/buffs/buffs_auto_gen.go':[('var bloodPactSpell = spelldata.MustFind(11767)','var bloodPactSpell = spelldata.Ranked(6307, 7804, 7805, 11766, 11767).Highest()')],
 'sim/warlock/pets.go':[('spellData.Firebolt.ByID(11763)','spellData.Firebolt.Highest()'),('spellData.LashOfPain.ByID(11780)','spellData.LashOfPain.Highest()'),
  # What it writes for level 60: the attack power is the line of EV-0075, the mana one sixtieth for each level (nobody read it). Real demons
  # strike critically five times in a hundred more than it says (tools/below60/spells.py).
  ('// The Voidwalker, Succubus and Felhunter share their level 60 stats','''func init() {
	if core.CharacterLevel < 60 {
		part := float64(core.CharacterLevel) / 60
		for summon, m := range petModels {
			for _, stat := range []stats.Stat{stats.Mana, stats.Intellect, stats.Strength} {
				m.baseStats[stat] *= part
			}
			if m.baseStats[stats.AttackPower] > 0 {
				m.baseStats[stats.AttackPower] = float64(3*core.CharacterLevel + 6)
			}
			m.baseStats[stats.PhysicalCritPercent] += 5
			petModels[summon] = m
		}
	}
}

// The Voidwalker, Succubus and Felhunter share their level 60 stats'''),
  # Real Imps leave .44 seconds between two bolts (tools/below60/spells.py).
  ('	config.ClassSpellMask = WarlockSpellImpFireBolt\n','	config.ClassSpellMask = WarlockSpellImpFireBolt\n	if core.CharacterLevel < 60 {\n		config.Cast.DefaultCast.GCD = 2440 * time.Millisecond\n	}\n')]})
GIVEN=dict(siphonLife='siphonLife',conflagrate='conflagrate',shadowburn='shadowburn',incinerate='incinerate',wrack='wrack') # the talent that teaches each
TRANCE=17941
def extra(ids):return {}
def rotation(ids,style,armed,finishing,talents,options,ranks,level):
    """The list of WarlockCombat.lua below level 60. ids: the spell of each word at its last rank. A line that asks for the aura of a talent he
    does not have is left out: the reference would read it as a yes."""
    def know(word):return ids.get(word) if word not in GIVEN or GIVEN[word] in talents else None
    out=List(armed,finishing);wrack=know('wrack')
    bolt=know('searingPain') if 'demonicBrand' in talents and not options.get('noBrand') and know('searingPain') else know('incinerate') or know('shadowBolt')
    if 'nightfall' in talents:out.cast(know('shadowBolt'),{'auraIsActive':aura(TRANCE,True)})
    for word,least,flag in (('baneOfAgony',10,'noAgony'),('corruption',8,'noCorruption'),('siphonLife',15,'noSiphon'),('immolate',6,'noImmolate')):
        if know(word) and not options.get(flag) and not(word=='immolate' and wrack):out.cast(know(word),every(no({'dotIsActive':spell(know(word))}),remains('OpGt',least)))
    if know('conflagrate') and not options.get('noConflagrate'):out.cast(know('conflagrate'),{'dotIsActive':spell(know('immolate') or 348)})
    if know('shadowburn') and not options.get('noShadowburn'):out.cast(know('shadowburn'))
    if wrack:
        # Cut after two seconds when Corruption or Bane of Agony has ended (ui/specs/warlock/dps/builds/aff_wrack.build.json).
        ended=lambda word:every(compare('OpGe',{'spellChanneledTicks':spell(wrack)},'2'),{'auraIsInactive':dict(sourceUnit={'type':'Target'},**aura(know(word),True))})
        out.channel(wrack,either(ended('corruption'),ended('baneOfAgony')))
    else:out.cast(bolt)
    tap=know('lifeTap') if not armed or wrack or level>=40 else None # out of mana: the wand until level 40, his own life then or with Wrack
    out.wand(ends=bool(tap));out.cast(tap)
    return out.text()

def fights():
    out=[]
    def add(kind,level,seed,tree,way=None,above=0,seconds=20,options={},**more):
        out.append(dict(kind=kind,level=level,seed=seed,tree=tree,way=way,foe=level+above,seconds=seconds,spread=5,options=options,**more))
    trees=('affliction','demonology','destruction')
    # The beta: one creature of his level, about twenty seconds, the three trees with the talents of real Warlocks.
    for level in (10,20,30,40,50):
        for tree in trees:
            for seed in (1,2):add('alone',level,seed,tree)
            add('long',level,3,tree,seconds=40,above=1+(level//10)%3)
    for level in (12,15,18,23,26,34,36,38,44,47,54,58):
        for j,tree in enumerate(trees):add('alone',level,4+j,tree,above=(level+j)%4-1 if level%2 else 0)
    # One player in three has his talents five levels early.
    for level,tree in ((20,'demonology'),(35,'affliction'),(36,'affliction'),(36,'destruction'),(38,'demonology')):add('ahead',level,44,tree,ahead=5)
    # The road that the addon advises.
    for level in (16,24,33,42,52):
        for tree in trees:add('road',level,7,tree,'road')
    # The wand has another share than the one of the beta: none, or most of the fight. Then it does all the work once the mana is gone.
    for level in (10,20,30,40,50):
        add('spells',level,11,trees[level//10%3],options=dict(finishing=0));add('finishing',level,11,trees[(level//10+1)%3],options=dict(finishing=12))
    for level,tree in ((14,'affliction'),(26,'demonology'),(35,'destruction'),(45,'affliction'),(55,'demonology')):add('dry',level,12,tree,seconds=90,bare=True)
    add('skill',20,13,'affliction',lack=9);add('skill',40,13,'demonology',options=dict(finishing=8),lack=30,above=3)
    # Another demon, or nobody.
    for level,demon in ((15,'Voidwalker'),(25,'Succubus'),(35,'Felhunter'),(45,'Voidwalker'),(55,'Succubus'),(32,'Succubus'),(22,'Voidwalker')):add('demon',level,14,trees[level%3],options=dict(demon=demon),above=level%4-1)
    # Other habits, creatures of other levels, ranks that he has not bought.
    for level in (22,37,52):add('plain',level,15,'affliction',options=dict(noAgony=True,noSiphon=True));add('plain',level,16,'destruction',options=dict(noCorruption=True,noConflagrate=True));add('plain',level,17,'demonology',options=dict(noImmolate=True,noBrand=True))
    for above in (-5,-3,-1,1,2,3):add('creature',35,18+above,'affliction',above=above);add('creature',25,28+above,'demonology',above=above,seconds=40,options=dict(demon='Succubus'))
    add('ranks',34,40,'affliction',missing=[7648,1106,2941]);add('ranks',50,41,'demonology',missing=[11667,11665,7641,11762,7802]);add('ranks',26,42,'destruction',missing=[6223,1088])
    return out

NAMES=dict(shadowBolt='Shadow Bolt',searingPain='Searing Pain',incinerate='Incinerate',conflagrate='Conflagrate',shadowburn='Shadowburn',immolate='Immolate',corruption='Corruption',baneOfAgony='Bane of Agony',siphonLife='Siphon Life',
 wrack='Wrack',lifeTap='Life Tap')
def names(vm):
    out={'5019/1':'Shoot','1260198':'Touch of the Grave'}
    ranks=vm.globals().DeltaSimCasterRanks
    for word,name in NAMES.items():
        for q in ranks[word].values():out[str(q[1])]=out[str(q[1])+'/1']=name
    for demon in ('Imp','Voidwalker','Succubus','Felhunter'):
        for word,name in (('firebolt','Firebolt'),('lashOfPain','Lash of Pain')):
            for q in ranks[word].values():out[demon+' '+str(q[1])]=name
        out[demon+' 1293697']=out[demon+' 1293698']='Demonic Brand'
        out[demon+' other_id:OtherActionAttack tag:14']='Demon Attack'
    return out
if __name__=='__main__':casters.main(sys.modules[__name__])
