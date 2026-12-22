"""Install only a tested local ZIP with optional deferral while WoW is running. Retain the previous verified ZIP."""
import os,re,sys,subprocess,hashlib,json,time
from pathlib import Path
from zipfile import ZipFile
from tempfile import NamedTemporaryFile, TemporaryDirectory, mkdtemp
root=Path(__file__).resolve().parents[1]
# Where the game keeps its addons on this machine. Nobody can guess it, so there is no default.
place=os.environ.get('DELTASIM_ADDONS')
addons=Path(place).resolve() if place else None
addon=addons and addons/'DeltaSim'
def require(ok,why):
    if not ok: raise RuntimeError(why)
def version(raw):
    return re.search(r'(?m)^## Version: ([0-9]+\.[0-9]+\.[0-9]+)',raw.decode('utf-8-sig'))[1]
def current():
    # The legacy installation can only be retired after verifying its original archive.
    present=[path for path in (addon,addons/'RogueSim') if os.path.lexists(path)]
    require(len(present)<2,'Both versions present. Resolve the duplicate before installing.')
    if not present:return None
    path=present[0]
    require(path.is_dir() and path.resolve()==path,'Unexpected addon directory')
    return path

def load(ver,name='DeltaSim'):
    require(name in ('DeltaSim','RogueSim') and re.fullmatch(r'\d+\.\d+\.\d+',ver),'Invalid package')
    with ZipFile(root/(name+'-'+ver+'.zip')) as z:
        require(not z.testzip() and len(z.namelist())==len({n.lower() for n in z.namelist()}),"Damaged or ambiguous archive")
        data={}
        for f in z.namelist():
            require(re.fullmatch(name+r'/(?:Art/[A-Za-z0-9_-]+\.tga|[A-Za-z0-9_-]+\.(?:lua|toc|md|csv)|LICENSE)',f),'Unexpected file '+f)
            data[f.split('/',1)[1]]=z.read(f)
    require(version(data[name+'.toc'])==ver,'Version mismatch')
    return data

def write(path,data):
    with NamedTemporaryFile(dir=path.parent,delete=False) as t:
        temp=Path(t.name)
        t.write(data)
    try:os.replace(temp,path)
    finally:
        if temp.exists():temp.unlink()
def matches(folder,data):
    if not folder.is_dir() or folder.resolve()!=folder:return False
    actual=set()
    for path in folder.rglob('*'):
        if path.resolve()!=path:return False
        key=path.relative_to(folder).as_posix()
        if path.is_dir() and key=='Art':continue
        if key not in data or not path.is_file() or path.read_bytes()!=data[key]:return False
        actual.add(key)
    return actual==set(data)

def deploy(src,prior,baseline):
    # Stage beside AddOns, on the same volume. Never load two copies, even on failure.
    with TemporaryDirectory(prefix='DeltaSim-stage-',dir=addons.parent) as temp:
        stage=Path(temp)/'DeltaSim'
        (stage/'Art').mkdir(parents=True)
        for key,data in src.items():write(stage/key,data)
        require(matches(stage,src),'Staged files differ from ZIP')
        require(current()==prior and (prior is None or matches(prior,baseline)),'Concurrent modification')
        backup=None
        if '--defer-in-game' in sys.argv or '--wait-for-exit' in sys.argv:ensure_closed()
        if prior:
            backup=Path(mkdtemp(prefix='DeltaSim-backup-',dir=addons.parent))/prior.name
            prior.rename(backup)
        try:
            stage.rename(addon)
            require(matches(addon,src),'Verification failed')
        except BaseException:
            if not stage.exists() and addon.exists():addon.rename(stage)
            if backup:backup.rename(prior)
            raise
        if backup:print('Previous installation preserved outside AddOns:',backup)

def game_open():
    processes=subprocess.check_output(['tasklist.exe','/fo','csv','/nh']).decode('utf8','replace')
    return bool(re.search(r'(?im)^"Wow(?:Classic|T|B|_Classic)?\.exe"',processes))

def ensure_closed():
    require(not game_open(),'WoW is open. Leave this build pending for the next run.')
def main():
    require(addons,'Set DELTASIM_ADDONS to the Interface/AddOns folder of the game.')
    report=json.loads((root/'.ref/verified-release.json').read_text(encoding="utf-8"))
    match=re.fullmatch(r'DeltaSim-(\d+\.\d+\.\d+)\.zip',report['zip'])
    require(match,'Invalid release name')
    new=match[1]
    require(hashlib.sha256((root/report['zip']).read_bytes()).hexdigest()==report['sha256'],'Unverified build')
    src=load(new)
    require(report['revision']==src['Catalog.lua'].decode('utf-8-sig').split()[4],"Wrong reference")
    for key,data in src.items():
        local=root/'LICENSE' if key=='LICENSE' else root/'DeltaSim'/key
        require(local.read_bytes()==data,'Working files changed since verification: '+str(key))
    prior=current()
    baseline={}
    old=None
    if prior:
        old=version((prior/(prior.name+'.toc')).read_bytes())
        baseline=load(old,prior.name)
        require(matches(prior,baseline),'Local changes inside the addon. No files replaced.')
        if prior==addon and new==old:
            print('Already installed and verified',new,len(src));return
        require(tuple(map(int,new.split('.')))>=tuple(map(int,old.split('.'))),'Refusing downgrade')
    print((prior.name+' '+old if prior else 'Clean install'),'-> DeltaSim',new,len(src),'files',flush=True)
    if '--apply' not in sys.argv:return
    if '--wait-for-exit' in sys.argv and game_open():
        print('Waiting for this WoW session to end before installing',new,flush=True)
        while game_open():time.sleep(10)
        require(json.loads((root/'.ref/verified-release.json').read_text(encoding="utf-8"))==report,
                'Pending build superseded. No files replaced.')
        require(hashlib.sha256((root/report['zip']).read_bytes()).hexdigest()==report['sha256'],'Pending ZIP changed.')
    if '--defer-in-game' in sys.argv or '--wait-for-exit' in sys.argv:ensure_closed()
    deploy(src,prior,baseline)
    print('Installed and verified',new,report['revision'],len(src))
if __name__=='__main__':main()
