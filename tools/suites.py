"""Every check that needs nothing but the files of the addon: two suites at a time, each in its own process.

    python tools/suites.py                  on the working tree
    python tools/suites.py --zip <archive>  on a release, as tools/package.py does
    python tools/suites.py dock rolls       only these"""
import os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import time
root=Path(__file__).resolve().parents[1]

SUITES=['ui --audit','engine --class ROGUE','window','engine --class HUNTER','engine --class PALADIN','display','essential','dock','workshop','social','search','ideal','explain','goals','fight','leveling','progression','classes','quests','reminders',
 'rolls','ingame','scenarios','combat_ui','combat_effects','use_order','hunter_melee','hunter_pets','paladin_vindicte','biomes','names','english','api','forge']
# What is not in that list, and why.
ASIDE={
 'check':'compares with the stored fights of WoWSims; tools/refresh.py runs it before the archive is made',
 'combat_check':'same','multi_check':'same','varied_check':'same','pets':'same',
 'planner_reference':'same','loot_reference':'same','set_reference':'same','capture_reference':'same','c3_reference':'same',
 'data_check':'reads the database of WoWSims in .ref/forever; tools/refresh.py runs it with --local',
 'modules':'same',
 'client_api':'reads the interface source of the client in .ref/wow-ui-source; run it after any new call to the client',
 'archive_checks':'checks the archive itself; tools/refresh.py runs it right after',
 'install_check':'tries the installer on a verified release; tools/refresh.py runs it with --local',
 'responsiveness':'measures durations, which depend on the machine',
 'detail':'prints one case beside WoWSims','timeline':'prints one fight',
 'pictures':'draws, for the documentation (tests/ui.py --render)',
 'glyphs':'drawing helper','parallel':'helper',
}

def run(archive=None,names=()):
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
    chosen=[s for s in SUITES if not names or s.split()[0] in names]
    # The largest already use every core.
    with ThreadPoolExecutor(2) as pool:codes=list(pool.map(one,chosen))
    return [s for s,code in zip(chosen,codes) if code]

if __name__=='__main__':
    args=sys.argv[1:];archive=None
    if '--zip' in args:
        i=args.index('--zip');archive=args[i+1];del args[i:i+2]
    failed=run(archive,args)
    sys.exit('Failed: '+', '.join(failed) if failed else 0)
