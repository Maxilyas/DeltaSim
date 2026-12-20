"""Refresh a reviewed WoWSims Forever revision in the build workspace. No game files are touched."""
from pathlib import Path
import sys,os,subprocess,shutil,json,re,hashlib
root=Path(__file__).resolve().parents[1]
os.chdir(root)
ref=root/'.ref'
src=ref/'forever'
public='https://github.com/wowsims/forever.git'
env=dict(os.environ,GOROOT=str(ref/'go'),GOPATH=str(ref),GOCACHE=str(ref/'gobuild'),GIT_TERMINAL_PROMPT='0',PYTHONIOENCODING='utf8')
env['PATH']=os.pathsep.join([str(ref/'bin'),str(ref/'go/bin'),env['PATH']])
env['PYTHONPATH']=os.pathsep.join([str(ref/'lib'),str(ref/'proto')])
env.pop('PYTHONOPTIMIZE',None)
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
    return (root/'RogueSim/Catalog.lua').read_text(encoding='utf8').split()[4]
def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check():
    new=target()
    local=pinned()
    from install import addon,version
    actual=version((addon/'RogueSim.toc').read_bytes())
    workspace=version((root/'RogueSim/RogueSim.toc').read_bytes())
    installed=(addon/'Catalog.lua').read_text(encoding="utf-8-sig").split()[4]
    print("Installed",actual,installed,"Workspace",workspace,local,"WoWSims",new,flush=True)
    if actual!=workspace or installed!=local:print("Workspace and game differ. Check pending build or install before advancing.")
    if new!=local:
        git('fetch','--no-tags','--depth=100','--filter=blob:none',public,'refs/heads/master')
        new=git("rev-parse","FETCH_HEAD")
        changes=git('diff','--name-only',local,new,'--','assets/database/db.json','ui/sim/constants/other.ts','ui/specs/rogue','ui/specs/hunter/dps','ui/specs/paladin/retribution','ui/sim/talents/trees/rogue.json','ui/sim/talents/trees/hunter.json','ui/sim/talents/trees/paladin.json','sim/hunter','sim/paladin','sim/rogue','sim/common','sim/core','sim/encounters','proto','go.mod','go.sum')
        print(new,git("log","-1","--format=%cs %s",new))
        print(changes or 'Pas de différence pertinente.')
        (ref/'pending-diff.txt').write_text(new+'\n'+changes+'\n',encoding='utf8')
def build(sha):
    if not re.fullmatch('[0-9a-f]{40}',sha) or git('rev-parse',sha)!=sha:raise ValueError("Use a fetched revision")
    if git("status","--porcelain","--untracked-files=no"):raise ValueError('Tracked files in the reference repository have local changes')
    if git('rev-parse','HEAD')!=sha:git("switch","--detach",sha)
    for filename in ['effects_test.go','reference_test.go']:
        path=src/'sim/rogue'/filename
        if git('ls-files','--','sim/rogue/'+filename):raise ValueError('Test name collision')
        shutil.copyfile(root/'tools'/filename,path)
    files=sorted(p.name for p in (src/'proto').glob('*.proto'))
    run(sys.executable,'-m','grpc_tools.protoc','-I./proto','--go_opt=Mgoogle/protobuf/descriptor.proto=google.golang.org/protobuf/types/descriptorpb','--go_out=./sim/core',*files,cwd=src)
    phase('tools/generate.py','--sets-only')
    def go(name,**settings):
        run(str(ref/'go/bin/go.exe'),'test','-tags=with_db','./sim/rogue','-run','^TestRogueSim'+name+'$','-count=1',cwd=src,**settings)
    go('Effects')
    phase('tools/generate.py')
    phase('tools/sources.py')
    phase('tools/releases.py')
    run(str(ref/'go/bin/go.exe'),'run','-tags=with_db','../../tools/class_bench.go',cwd=src,RS_TRIALS='1000',RS_PETS='')
    run(str(ref/'go/bin/go.exe'),'run','-tags=with_db','../../tools/class_bench.go',cwd=src,RS_TRIALS='500',RS_PETS='1')
    phase('tools/gear_modules.py')
    for key,n in [('',1000),('_raid',1000),('_eranikus',1000),('_sets',1000),('_planner',1000),('_loot',2000),('_captures',5000)]:
        print('WoWSims',key,n,flush=True)
        go('Reference',RS_N=str(n),RS_RAID=key)
    data={'revision':sha,'inputs':{str(x.relative_to(root)):digest(x) for x in inputs()}}
    (ref/'reference-check.json').write_text(json.dumps(data,indent=2),encoding='utf8')
def inputs():
    return [root/'RogueSim'/f for f in ('Catalog.lua','Rotation.lua','Presets.lua','Sources.lua')]+sorted((root/'tests').glob('reference*.json'))+[root/'tests/builds.json',root/'tools/reference_test.go',root/'tools/effects_test.go']
def guard():
    data=json.loads((ref/'reference-check.json').read_text())
    if not git('rev-parse','HEAD')==pinned()==data['revision'] or data['inputs']!={str(x.relative_to(root)):digest(x) for x in inputs()}:
        raise ValueError('Regenerate all references for this version')
def validate():
    guard()
    phase('tests/check.py','1000','--parallel','--strict','--save')
    for t in ('planner','loot','set','capture'):phase('tests/'+t+'_reference.py')
    report={str(p.relative_to(root)):digest(p) for p in list((root/'tests').glob('*comparison.json'))+[root/'RogueSim'/f for f in ('Engine.lua','Profiles.lua','Data.lua','Items.lua','Abilities.lua','Extras.lua','Character.lua')]}
    (ref/'model-check.json').write_text(json.dumps(report,indent=2),encoding='utf8')
def package():
    guard()
    phase('tools/releases.py')
    run(str(ref/'go/bin/go.exe'),'run','-tags=with_db','../../tools/class_bench.go',cwd=src,RS_TRIALS='1000',RS_PETS='')
    run(str(ref/'go/bin/go.exe'),'run','-tags=with_db','../../tools/class_bench.go',cwd=src,RS_TRIALS='500',RS_PETS='1')
    phase('tools/gear_modules.py')
    phase('tests/data_check.py')
    phase('tests/combat_check.py','--save')
    phase('tests/pets.py','--save')
    phase('tests/multi_check.py','--save')
    phase('tests/varied_check.py','--save')
    for path,sig in json.loads((ref/'model-check.json').read_text()).items():
        if digest(path)!=sig: raise ValueError('Revalidate model '+path)
    version=re.search(r'## Version: ([\d.]+)',(root/'RogueSim/RogueSim.toc').read_text(encoding='utf8'))[1]
    archive='RogueSim-'+version+'.zip'
    from install import addon,version as installed_version
    if installed_version((addon/'RogueSim.toc').read_bytes())==version:
        raise ValueError('Keep the installed release immutable. Increment the version first.')
    phase('tools/package.py')
    phase('tests/archive_checks.py')
    phase('tests/modules.py','--zip',archive,'--render')
    phase('tests/combat_ui.py','--zip',archive,'--render')
    phase('tests/combat_effects.py','--zip',archive)
    phase('tests/scenarios.py','--zip',archive)
    phase('tests/guide_preview.py','--zip',archive)
    (ref/'verified-release.json').write_text(json.dumps(dict(zip=archive,sha256=digest(archive),revision=pinned())),encoding='utf8')
    try:
        phase('tests/install_check.py')
    except BaseException:
        (ref/'verified-release.json').unlink(missing_ok=True)
        raise
if __name__=="__main__":
    if not __debug__:raise SystemExit("Assertions required")
    mode=sys.argv[1] if len(sys.argv)>1 else 'check'
    if mode=='check':check()
    elif mode=='build':build(sys.argv[2])
    elif mode=='validate':validate()
    elif mode=='package':package()
    else:raise SystemExit("check | build <reviewed-sha> | validate | package")
