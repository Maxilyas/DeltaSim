"""Refresh a reviewed WoWSims Forever revision in the build workspace. No game files are touched."""
from pathlib import Path
import sys,os,subprocess,shutil,json,re,hashlib
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parents[1]
os.chdir(root)
ref=root/'.ref'
src=ref/'forever'
public='https://github.com/wowsims/forever.git'
env=dict(os.environ,GOROOT=str(ref/'go'),GOPATH=str(ref),GOCACHE=str(ref/'gobuild'),GIT_TERMINAL_PROMPT='0',PYTHONIOENCODING='utf8')
env['PATH']=os.pathsep.join([str(ref/'bin'),str(ref/'go/bin'),env['PATH']])
env['PYTHONPATH']=os.pathsep.join([str(ref/'lib'),str(ref/'proto'),*filter(None,[os.getenv('PYTHONPATH')])])
env.pop('PYTHONOPTIMIZE',None)
for name in ('RS_SAMPLES','RS_ONLY','RS_TARGETS','RS_VARIATION','RS_PETS','RS_DETAILS','RS_READY','RS_HABITS','RS_PIECES','RS_TALENTS','RS_SETS','RS_WEAR','RS_CASE','RS_TRACE','RS_OUT','RS_SWAPS','RS_WAYS','RS_EFFECTS','RS_KIND','RS_IN','RS_STATE'):
    env.pop(name,None)
def run(*args,cwd=root,read=False,**options):
    return subprocess.run(args,cwd=cwd,env={**env,**options},check=True,encoding="utf-8",stdout=subprocess.PIPE if read else None,timeout=2400).stdout
def git(*args):
    return run('git',*args,cwd=src,read=True).strip()
def phase(*args):
    print(">>",*args,flush=True)
    run(sys.executable,'-u',*args)
def target():
    sha=git('ls-remote','--exit-code',public,'refs/heads/master').split()[0]
    if not re.fullmatch('[a-f0-9]{40}',sha):raise ValueError("Unexpected revision")
    return sha
def pinned():
    return (root/'DeltaSim/Catalog.lua').read_text(encoding='utf8').split()[4]
def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check():
    new=target()
    local=pinned()
    from install import current,version
    addon=current()
    actual=version((addon/(addon.name+'.toc')).read_bytes()) if addon else None
    workspace=version((root/'DeltaSim/DeltaSim.toc').read_bytes())
    installed=(addon/'Catalog.lua').read_text(encoding="utf-8-sig").split()[4] if addon else None
    if addon and addon.name!='DeltaSim':print('Legacy installation pending replacement:',addon.name)
    print("Installed",actual,installed,"Workspace",workspace,local,"WoWSims",new,flush=True)
    if actual!=workspace or installed!=local:print("Workspace and game differ. Check pending build or install before advancing.")
    if new!=local:
        git('fetch','--no-tags','--depth=100','--filter=blob:none',public,'refs/heads/master')
        new=git("rev-parse","FETCH_HEAD")
        changes=git('diff','--name-only',local,new,'--','assets/database/db.json','ui/sim/constants/other.ts','ui/specs/rogue','ui/specs/hunter/dps','ui/specs/paladin','ui/sim/talents/trees/rogue.json','ui/sim/talents/trees/hunter.json','ui/sim/talents/trees/paladin.json','sim/hunter','sim/paladin','sim/rogue','sim/common','sim/core','sim/encounters','proto','go.mod','go.sum')
        print(new,git("log","-1","--format=%cs %s",new))
        print(changes or 'Pas de différence pertinente.')
        (ref/'pending-diff.txt').write_text(new+'\n'+changes+'\n',encoding='utf8')
def build(sha):
    if not re.fullmatch('[0-9a-f]{40}',sha) or git('rev-parse',sha)!=sha:raise ValueError("Use a fetched revision")
    if git("status","--porcelain","--untracked-files=no"):raise ValueError('Tracked files in the reference repository have local changes')
    if git('rev-parse','HEAD')!=sha:git("switch","--detach",sha)
    for filename in ['effects_test.go','reference_test.go','poison_test.go']:
        path=src/'sim/rogue'/filename
        if git('ls-files','--','sim/rogue/'+filename):raise ValueError('Test name collision')
        shutil.copyfile(root/'tools'/filename,path)
    files=sorted(p.name for p in (src/'proto').glob('*.proto'))
    run(sys.executable,'-m','grpc_tools.protoc','-I./proto','--go_opt=Mgoogle/protobuf/descriptor.proto=google.golang.org/protobuf/types/descriptorpb','--go_out=./sim/core',*files,cwd=src)
    phase('tools/generate.py','--sets-only')
    def go(name,**settings):
        run(str(ref/'go/bin/go.exe'),'test','-tags=with_db','./sim/rogue','-run','^TestDeltaSim'+name+'$','-count=1',cwd=src,**settings)
    go('Effects')
    phase('tools/generate.py')
    phase('tools/sources.py')
    phase('tools/gear.py')
    phase('tools/paladin_ranks.py')
    phase('tools/hunter_ranks.py')
    phase('tools/warrior_ranks.py')
    phase('tools/caster_ranks.py')
    phase('tools/striker_ranks.py')
    phase('tools/areas.py')
    phase('tools/releases.py')
    phase('tools/auras.py')
    phase('tools/rogue_ranks.py')
    run(str(ref/'go/bin/go.exe'),'run','-tags=with_db','../../tools/class_bench.go',cwd=src,RS_TRIALS='1000',RS_PETS='')
    run(str(ref/'go/bin/go.exe'),'run','-tags=with_db','../../tools/class_bench.go',cwd=src,RS_TRIALS='500',RS_PETS='1')
    run(str(ref/'go/bin/go.exe'),'run','-tags=with_db','../../tools/class_bench.go',cwd=src,RS_TRIALS='4000',RS_READY='1')
    for targets,variation in [('1,2,3,4,5,8',''),('','5')]:
        run(str(ref/'go/bin/go.exe'),'run','-tags=with_db','../../tools/class_bench.go',cwd=src,
            RS_TRIALS='1000',RS_TARGETS=targets,RS_VARIATION=variation)
    sys.path.insert(0,str(root/'tests'));import casters
    for token,(name,_) in casters.CLASSES.items():
        for more in ({},{'RS_VARIATION':'5'},{'RS_TARGETS':'1,2,3,4,5,8'},{'RS_SWAPS':casters.swaps(token)},*([{'RS_WAYS':casters.ways(token)}] if casters.ways(token) else [])):
            run(str(ref/'go/bin/go.exe'),'run','-tags=with_db','../../tools/caster_bench.go',name,cwd=src,RS_TRIALS=str(casters.TRIALS[token]['RS_SWAPS' in more]),**more)
    # The Priest's page with one talent or one habit changed.
    import priest
    for kind in ('talents','habits'):
        run(str(ref/'go/bin/go.exe'),'run','-tags=with_db','../../tools/caster_bench.go','priest',cwd=src,RS_TRIALS='10000',RS_EDITS=priest.edits(kind),RS_OUT=str(root/('tests/priest_%s_refs.json'%kind)))
    # The Warrior: his cases, then the plain statistics of his sets, which his module reads.
    for settings in ({},dict(RS_VARIATION='5'),dict(RS_TARGETS='1,2,3,4,5,8'),dict(RS_HABITS='1'),dict(RS_PIECES='1'),dict(RS_TALENTS='1'),dict(RS_SETS='1')):
        run(str(ref/'go/bin/go.exe'),'run','-tags=with_db','../../tools/warrior_bench.go',cwd=src,RS_TRIALS='5000',**settings)
    # The cat Druid: the same, with the sets that his module reads.
    for settings in ({},dict(RS_VARIATION='5'),dict(RS_TARGETS='1,2,3,4,5,8'),dict(RS_HABITS='1'),dict(RS_TALENTS='1'),dict(RS_SETS='1')):
        run(str(ref/'go/bin/go.exe'),'run','-tags=with_db','../../tools/cat_bench.go',cwd=src,RS_TRIALS='4000',**settings)
    phase('tools/warrior_rotation.py')
    phase('tools/gear_modules.py')
    # Then every piece that he can wear, one at a time, with a bench built once.
    bench=ref/'bin/warrior_bench.exe';bench.parent.mkdir(exist_ok=True)
    run(str(ref/'go/bin/go.exe'),'build','-tags=with_db','-o',str(bench),'../../tools/warrior_bench.go',cwd=src)
    for old in (ref/'wear').glob('*.json'):old.unlink()
    env['WARRIOR_BENCH']=str(bench);phase('tools/warrior_wear.py')
    # The Shaman who strikes: his cases, the statistics of his characters at random, then every piece one at a time.
    bench=ref/'bin/enhancement_bench.exe'
    run(str(ref/'go/bin/go.exe'),'build','-tags=with_db','-o',str(bench),'../../tools/enhancement_bench.go',cwd=src)
    for settings in (dict(RS_TRIALS='10000'),dict(RS_VARIATION='5'),dict(RS_TARGETS='1,2,3,4,5,8'),*(dict(RS_KIND=kind) for kind in ('gear','habits','talents')),dict(RS_KIND='sheets',RS_IN='../../tests/enhancement_sheets.json'),dict(RS_KIND='any',RS_IN='../../tests/enhancement_any_refs.json',RS_TRIALS='4000')):
        run(str(bench),cwd=src,**{'RS_TRIALS':'5000',**settings})
    env['ENHANCEMENT_BENCH']=str(bench);phase('tools/enhancement_wear.py')
    bench=ref/'bin/cat_bench.exe'
    run(str(ref/'go/bin/go.exe'),'build','-tags=with_db','-o',str(bench),'../../tools/cat_bench.go',cwd=src)
    for old in (ref/'cat').glob('*.json'):old.unlink()
    env['CAT_BENCH']=str(bench);phase('tools/cat_wear.py')
    # The tanks: their cases, then one change of gear at a time.
    bench=ref/'bin/tank_bench.exe'
    run(str(ref/'go/bin/go.exe'),'build','-tags=with_db','-o',str(bench),'../../tools/tank_bench.go',cwd=src)
    env['TANK_BENCH']=str(bench)
    for name,token in (('warrior','WARRIOR'),('paladin','PALADIN'),('bear','DRUID')):
        for settings in ({},dict(RS_VARIATION='5'),dict(RS_TARGETS='2,3,4'),dict(RS_WAYS='1'),*([dict(RS_OWN='1',RS_TRIALS='10000')] if name=='bear' else [])):run(str(bench),name,cwd=src,**{'RS_TRIALS':'5000',**settings})
        phase('tools/tank_wear.py',token)
    # The healers: the list that DeltaSim plays, written for the reference, then its fights.
    bench=ref/'bin/heal_bench.exe'
    run(str(ref/'go/bin/go.exe'),'build','-tags=with_db','-o',str(bench),'../../tools/heal_bench.go',cwd=src)
    for name,file in (('heal_check','heal'),('heal_paladin','heal_paladin'),('heal_shaman','heal_shaman')):
        phase('tests/'+name+'.py','cases','.ref/'+file+'.cases.json')
        run(str(bench),'../'+file+'.cases.json','../../tests/'+file+'_refs.json',cwd=src)
    # Talents that no guide publishes, class by class: this bench reads the text that the player copies.
    bench=ref/'bin/any_bench.exe'
    run(str(ref/'go/bin/go.exe'),'build','-tags=with_db','-o',str(bench),'../../tools/any_bench.go',cwd=src)
    env['ANY_BENCH']=str(bench);phase('tests/odd.py','--save')
    # The same for the Rogue, who has only this bench: his usual cases are those of go('Reference') below.
    bench=ref/'bin/rogue_bench.exe'
    run(str(ref/'go/bin/go.exe'),'build','-tags=with_db','-o',str(bench),'../../tools/rogue_bench.go',cwd=src)
    for old in (ref/'rogue').glob('*.json'):old.unlink()
    env['ROGUE_BENCH']=str(bench);phase('tools/rogue_wear.py')
    run(str(ref/'go/bin/go.exe'),'run','-tags=with_db','../../tools/area_bench.go',cwd=src,RS_TRIALS='1000')
    for key,n in [('',1000),('_raid',1000),('_eranikus',1000),('_c3',1000),('_sets',1000),('_multi',1000),('_planner',1000),('_loot',2000),('_captures',5000)]:
        print('WoWSims',key,n,flush=True)
        go('Reference',RS_N=str(n),RS_RAID=key)
    go('Poisons',RS_N='4000')
    data={'revision':sha,'inputs':{str(x.relative_to(root)):digest(x) for x in inputs()}}
    (ref/'reference-check.json').write_text(json.dumps(data,indent=2),encoding='utf8')
def inputs():
    return [root/'DeltaSim'/f for f in ('Catalog.lua','Rotation.lua','WarriorRotation.lua','Presets.lua','Sources.lua','Gear.lua','Areas.lua')]+sorted((root/'tests').glob('reference*.json'))+sorted((root/'tests').glob('*_refs.json'))+[root/'tools/class_bench.go',root/'tools/caster_bench.go',root/'tools/warrior_bench.go',root/'tools/enhancement_bench.go',root/'tools/tank_bench.go',root/'tests/builds.json',root/'tools/reference_test.go',root/'tools/effects_test.go']
def guard():
    data=json.loads((ref/'reference-check.json').read_text())
    if not git('rev-parse','HEAD')==pinned()==data['revision'] or data['inputs']!={str(x.relative_to(root)):digest(x) for x in inputs()}:
        raise ValueError('Regenerate all references for this version')
def validate():
    guard()
    phase('tests/check.py','1000','--parallel','--strict','--save')
    for t in ('planner','loot','set','capture','c3'):phase('tests/'+t+'_reference.py')
    report={str(p.relative_to(root)):digest(p) for p in list((root/'tests').glob('*comparison.json'))+[root/'DeltaSim'/f for f in ('Engine.lua','Profiles.lua','Data.lua','Items.lua','Abilities.lua','Extras.lua','Character.lua')]}
    (ref/'model-check.json').write_text(json.dumps(report,indent=2),encoding='utf8')
def package():
    guard()
    phase('tools/releases.py')
    phase('tools/auras.py')
    run(str(ref/'go/bin/go.exe'),'run','-tags=with_db','../../tools/class_bench.go',cwd=src,RS_TRIALS='1000',RS_PETS='')
    run(str(ref/'go/bin/go.exe'),'run','-tags=with_db','../../tools/class_bench.go',cwd=src,RS_TRIALS='500',RS_PETS='1')
    run(str(ref/'go/bin/go.exe'),'run','-tags=with_db','../../tools/class_bench.go',cwd=src,RS_TRIALS='4000',RS_READY='1')
    phase('tools/gear.py')
    phase('tools/gear_modules.py')
    phase('tools/tank_effects.py')
    phase('tests/data_check.py')
    phase('tests/combat_check.py','--save')
    phase('tests/pets.py','--save')
    phase('tests/multi_check.py','--save')
    phase('tests/varied_check.py','--save')
    phase('tests/warrior_check.py','--strict')
    phase('tests/rogue_check.py','--strict')
    phase('tests/enhancement_check.py','all','3000','--parallel','--save','--strict')
    phase('tests/enhancement_check.py','wear','any','1000','--strict')
    phase('tests/cat_check.py','--strict');phase('tests/cat_check.py','3000','--save')
    for name in ('heal_check','heal_paladin','heal_shaman','heal_druid'):phase('tests/'+name+'.py','--save')
    phase('tests/tank_check.py','--strict');phase('tests/tank_check.py','refs','multi','3000','--save')
    for path,sig in json.loads((ref/'model-check.json').read_text()).items():
        if digest(path)!=sig: raise ValueError('Revalidate model '+path)
    finish(local=True)

def release(local=False):
    sys.path.insert(0,str(root/'tests'));import casters
    # Replay the stored Go samples against the current Lua, even when only a rotation changed.
    for name in ('combat','pet','multi','varied','heal','heal_paladin','heal_shaman','odd',*(p.name[:-10] for p in sorted((root/'tests').glob('*_refs.json')) if p.name.split('_')[0] in {n for n,_ in casters.CLASSES.values()}),'warrior',*['warrior_'+n for n in ('varied','multi','habits','pieces','talents','wear')],'rogue_wear',*['enhancement'+n for n in ('','_varied','_multi','_gear','_habits','_talents','_wear','_any')],'cat',*['cat_'+n for n in ('varied','multi','habits','talents','wear')],*['warrior_tank'+n for n in ('','_varied','_multi','_ways','_wear')]):
        rows=json.loads((root/'tests'/(name+'_refs.json')).read_text(encoding='utf8'))
        # druid_effects_refs.json is one sheet and its changes: it names no revision.
        if not rows or isinstance(rows,list) and any(row['Revision']!=pinned() for row in rows):
            raise ValueError('Different WoWSims revision in '+name+'_refs.json')
    if local:
        if git('rev-parse','HEAD')!=pinned():raise ValueError('Check the local WoWSims revision')
        phase('tests/data_check.py')
    jobs=[('tests/check.py','1000','--parallel','--strict','--save')]
    jobs.extend(('tests/'+name+'.py','--save') for name in ('multi_check','combat_check','varied_check','pets'))
    jobs.append(('tests/biomes.py','1000','--save'))
    jobs.extend(('tests/'+name+'_check.py','--strict') for name in ('warrior','rogue','cat','tank'))
    jobs.append(('tests/enhancement_check.py','all','3000','--parallel','--save','--strict'))
    jobs.append(('tests/cat_check.py','3000','--save'))
    jobs.append(('tests/tank_check.py','refs','multi','3000','--save'))
    jobs.extend(('tests/'+name+'.py','--save') for name in ('heal_check','heal_paladin','heal_shaman','heal_druid'))
    jobs.extend(('tests/'+name+'_reference.py',) for name in ('planner','loot','set','capture','c3'))
    with ThreadPoolExecutor(max_workers=min(6,os.cpu_count() or 1)) as workers:
        list(workers.map(lambda args:phase(*args),jobs))
    finish(local)

def finish(local):
    from install import addon,version as installed_version,write
    version=re.search(r'## Version: ([\d.]+)',(root/'DeltaSim/DeltaSim.toc').read_text(encoding='utf8'))[1]
    archive='DeltaSim-'+version+'.zip'
    # Where no game is installed, there is no release to keep.
    manifest=addon and addon/'DeltaSim.toc'
    if manifest and (local or (root/archive).exists()) and manifest.is_file() and installed_version(manifest.read_bytes())==version:
        raise ValueError('Keep the installed release immutable. Increment the version first.')
    phase('tools/package.py')
    phase('tests/archive_checks.py')
    # Pictures to look at before publishing: the suites have already checked every page without drawing it.
    if Path('C:/Windows/Fonts/segoeui.ttf').is_file():phase('tests/ui.py','--zip',archive,'--render')
    if local:
        phase('tests/modules.py','--zip',archive)
        stamp=ref/'verified-release.json'
        old=stamp.read_bytes() if stamp.is_file() else None
        write(stamp,json.dumps(dict(zip=archive,sha256=digest(archive),revision=pinned())).encode())
        try:
            phase('tests/install_check.py')
        except BaseException:
            if old is None:stamp.unlink(missing_ok=True)
            else:write(stamp,old)
            raise
    # Keep the last working download until all tests (including the ZIP itself) passed.
    write(root/'DeltaSim.zip',(root/archive).read_bytes())
    print('DeltaSim.zip',version,digest(archive),flush=True)
if __name__=="__main__":
    if not __debug__:raise SystemExit("Assertions required")
    mode=sys.argv[1] if len(sys.argv)>1 else 'check'
    if mode=='check':check()
    elif mode=='build':build(sys.argv[2])
    elif mode=='validate':validate()
    elif mode=='package':package()
    elif mode=='release' and sys.argv[2:] in ([],['--local']):release('--local' in sys.argv)
    else:raise SystemExit('check | build <reviewed-sha> | validate | package | release [--local]')
