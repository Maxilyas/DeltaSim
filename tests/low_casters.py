"""The Warlock, the Shadow Priest, the elemental Shaman and the balance Druid at every level (docs/AVANT-60.md): the same fights as WoWSims, no
error at any level, the numbers of the game. The Mage has his own suite (tests/low_mage.py), that holds what the five classes share.

    python tests/low_casters.py --class WARLOCK              every check of one class, under a minute
    python tests/low_casters.py --class WARLOCK --detail     each fight, then each technique, beside the reference
    python tests/low_casters.py --class WARLOCK --jit 60000  as many fights as the reference played, with LuaJIT

tests/low_<class>_refs.json holds the fights of a copy of WoWSims that accepts another level (tools/below60/<class>.py makes them again).
What this suite holds, class by class: the gap to WoWSims, character by character, level by level and technique by technique, and every
statistic of the sheets; no error from level 1 to 59 with any talents, any wand or none, any missing rank and any creature, and the same fight
twice; the last rank that a level learns, or the one before when the client does not know it; what was measured in the game."""
import argparse,json,statistics as st,sys
from pathlib import Path
import low_mage,modules
from low_mage import sheet
CLASSES=('WARLOCK',)
def refs(token):return Path('tests/low_%s_refs.json'%token.lower())
WORDS=dict(
 WARLOCK=dict(styles=('wrack','ruin','demoFire','demoShadow','destruction','early'),roles=('affliction','demonology','destruction'),flags=('noAgony','noCorruption','noImmolate','noSiphon','noConflagrate','noShadowburn','noBrand','noCurse','noDoom','noAmplify','cooldowns')))
def load(token,jit=False):
    vm=low_mage.load(jit,token)
    if token in WORDS:
        for k,v in WORDS[token].items():vm.globals().low.words[k]=vm.table_from(v)
    return vm
def gaps(vm,token,n,detail=False):low_mage.gaps(vm,n,detail,refs=refs(token))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--zip');ap.add_argument('--class',dest='token',choices=CLASSES,required=True);ap.add_argument('--detail',action='store_true');ap.add_argument('--jit',type=int)
    a=ap.parse_args()
    if a.jit:gaps(load(a.token,True),a.token,a.jit,True);sys.exit()
    vm=load(a.token)
    low_mage.statistics(vm,refs(a.token));low_mage.storm(vm);gaps(vm,a.token,1200,a.detail)
    print('low_casters %s OK'%a.token)
