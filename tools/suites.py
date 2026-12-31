"""Every check that needs nothing but the files of the addon: two suites at a time, each in its own process.

    python tools/suites.py                  on the working tree
    python tools/suites.py --zip <archive>  on a release, as tools/package.py does
    python tools/suites.py dock rolls       only these
    python tools/suites.py --part 2/4       one share of the list, for .github/workflows/release.yml"""
import os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import time
root=Path(__file__).resolve().parents[1]

SUITES=['ui --audit','hover','engine --class ROGUE','low_rogue','window','engine --class HUNTER','engine --class PALADIN','engine --class MAGE','mage','engine --class WARRIOR','engine --class WARRIOR.tank','tank','engine --class PALADIN.tank','paladin_tank','engine --class PRIEST','priest','engine --class PRIEST.smite','smite','engine --class PRIEST.disc','heals','engine --class PALADIN.holy','paladin_holy','engine --class SHAMAN.restoration','shaman_heal','engine --class DRUID.restoration','druid_heal','heal_druid','engine --class SHAMAN','shaman','engine --class SHAMAN.enhancement','enhancement','engine --class DRUID','druid','engine --class DRUID.cat','cat','engine --class DRUID.tank','druid_tank','stage','engine --class WARLOCK','warlock','display','essential','dock','workshop','social','search','ideal','explain','goals','fight','leveling','progression','classes','quests','reminders','logbook','checkup','present',
 'rolls','simple','ingame','scenarios','combat_ui','combat_effects','ready','estimate','experts','bar','words','auction','melee','beta','use_order','hunter_melee','hunter_pets','odd','lists','paladin_vindicte','low_paladin','low_tank','low_healer','low_tank_dps','turns','warrior','low_warrior','low_hunter','low_mage','low_casters --class WARLOCK','low_casters --class PRIEST','low_casters --class SHAMAN','low_casters --class DRUID','low_enhancement','low_cat','short','rogue','swings','biomes','names','english','clicks','api','forge','publish','docs','outfits','combos','healers','login','memory','gearscore','shares']
# What is not in that list, and why.
ASIDE={
 'check':'compares with the stored fights of WoWSims; tools/refresh.py runs it before the archive is made',
 'combat_check':'same','multi_check':'same','varied_check':'same','warrior_check':'same','pets':'same',
 'enhancement_check':'compares every case of the Shaman who strikes with WoWSims; tools/refresh.py runs it before the archive is made',
 'tank_check':'compares the tanks with the stored fights of WoWSims, on their three measures; tools/refresh.py runs it before the archive is made',
 'heal_check':'compares the healers with the stored fights of WoWSims, spell by spell; tools/refresh.py runs it before the archive is made',
 'heal_paladin':'the same for the Paladin who heals','heal_shaman':'the same for the Shaman who heals',
 'cat_check':'compares the cat Druid with the stored fights of WoWSims; tools/refresh.py runs it before the archive is made',
 'rogue_check':'compares every piece of the Rogue with WoWSims, once tools/rogue_wear.py has written its file',
 'class_check':'compares every piece of the Hunter and the Paladin with WoWSims, once tools/class_wear.py has written its file',
 'any_check':'compares characters drawn by lot with WoWSims, played there on the spot by tools/any_bench.go',
 'planner_reference':'same','loot_reference':'same','set_reference':'same','capture_reference':'same','c3_reference':'same',
 'data_check':'reads the database of WoWSims in .ref/forever; tools/refresh.py runs it with --local',
 'modules':'same',
 'client_api':'reads the interface source of the client in .ref/wow-ui-source; run it after any new call to the client',
 'archive_checks':'checks the archive itself; tools/refresh.py runs it right after',
 'install_check':'tries the installer on a verified release; tools/refresh.py runs it with --local',
 'responsiveness':'measures durations, which depend on the machine',
 'detail':'prints one case beside WoWSims','timeline':'prints one fight',
 'pictures':'draws, for the documentation (tests/ui.py --render)',
 'glyphs':'drawing helper','parallel':'helper','casters':'helper of the comparisons with WoWSims, for the classes that fight with spells',
}

# Seconds of one core, on 22 December 2026: measured for the first fifteen, drawn from the logs of a full list for the
# others. Only the proportions matter, to give each machine of the release its share. A suite without a number counts for 60.
COST={'window':267,'hover':45,'social':97,'mage':90,'workshop':68,'engine --class WARRIOR':60,'engine --class WARRIOR.tank':60,'tank':40,'engine --class PALADIN.tank':60,'paladin_tank':55,'engine --class DRUID.tank':36,'druid_tank':55,'display':51,'engine --class HUNTER':43,'engine --class MAGE':40,'engine --class WARLOCK':60,'warlock':60,
 'ui --audit':40,'low_rogue':30,'engine --class PALADIN':36,'engine --class PRIEST':30,'priest':60,'engine --class PRIEST.smite':30,'smite':20,'engine --class PRIEST.disc':40,'heals':75,'engine --class PALADIN.holy':40,'paladin_holy':75,'engine --class SHAMAN.restoration':40,'shaman_heal':75,'engine --class DRUID.restoration':40,'druid_heal':60,'heal_druid':8,'engine --class SHAMAN':38,'shaman':34,'engine --class SHAMAN.enhancement':40,'enhancement':105,'engine --class DRUID':34,'druid':25,'engine --class DRUID.cat':45,'cat':60,'dock':25,'essential':18,'publish':3,'docs':1,
 'english':550,'search':240,'ideal':150,'forge':100,'classes':90,'engine --class ROGUE':60,'progression':60,'fight':50,'goals':45,'quests':40,'rolls':35,'simple':25,
 'scenarios':25,'leveling':15,'combat_ui':12,'ready':10,'use_order':9,'hunter_pets':8,'ingame':8,'explain':6,'reminders':6,'logbook':6,'present':30,'stage':20,
 'clicks':60,'outfits':25,'combos':150,'healers':5,'login':60,'gearscore':40,'shares':170,'words':170,'auction':60,'melee':70,'bar':40,'memory':25,'beta':240,'low_tank':20,'low_healer':20,'low_tank_dps':90,'turns':60,'biomes':5,'names':5,'combat_effects':5,'hunter_melee':5,'odd':60,'lists':55,'warrior':5,'rogue':5,'swings':8,'paladin_vindicte':4,'low_paladin':34,'low_warrior':35,'low_hunter':25,'low_mage':25,'low_casters --class WARLOCK':36,'low_casters --class PRIEST':16,'low_casters --class SHAMAN':16,'low_casters --class DRUID':16,'low_enhancement':27,'low_cat':22,'short':110,'api':4}
def share(i,n):
    """The i-th of n parts of the list, as even as these numbers allow. Each suite is in one part, once."""
    load=[0]*n;mine=[]
    for s in sorted(SUITES,key=lambda s:-COST.get(s,60)):
        j=load.index(min(load));load[j]+=COST.get(s,60)
        if j==i-1:mine.append(s)
    return mine
def run(archive=None,names=(),chosen=None):
    """The suites that failed. Every file of tests/ is either run or listed above with its reason."""
    known=[s.split()[0] for s in SUITES]
    files={p.stem for p in (root/'tests').glob('*.py')}
    assert files==set(known)|set(ASIDE) and not set(known)&set(ASIDE),files^(set(known)|set(ASIDE))
    def one(suite):
        name,*options=suite.split();start=time()
        done=subprocess.run([sys.executable,'tests/'+name+'.py',*(['--zip',str(archive)] if archive else []),*options],
            cwd=root,env={**os.environ,'PYTHONIOENCODING':'utf8'},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf8')
        print('== %s: %s, %d s\n%s'%(suite,'FAILED' if done.returncode else 'OK',time()-start,done.stdout),flush=True)
        return done.returncode
    if chosen is None:chosen=[s for s in SUITES if not names or s.split()[0] in names]
    # The largest already use every core.
    with ThreadPoolExecutor(2) as pool:codes=list(pool.map(one,chosen))
    return [s for s,code in zip(chosen,codes) if code]

if __name__=='__main__':
    args=sys.argv[1:];archive=chosen=None
    if '--zip' in args:
        i=args.index('--zip');archive=args[i+1];del args[i:i+2]
    if '--part' in args:
        i=args.index('--part');chosen=share(*map(int,args[i+1].split('/')));del args[i:i+2]
    failed=run(archive,args,chosen)
    sys.exit('Failed: '+', '.join(failed) if failed else 0)
