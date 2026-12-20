"""Install only a tested local ZIP with optional deferral while WoW is running. Retain the previous verified ZIP."""
import os,re,sys,subprocess,hashlib,json
from pathlib import Path
from zipfile import ZipFile
from tempfile import NamedTemporaryFile
root=Path(__file__).resolve().parents[1]
addons=Path(os.environ.get('DELTASIM_ADDONS',r'F:\World Of Warcraft\_forever_\Interface\AddOns')).resolve()
addon=addons/'RogueSim'
def require(ok,why):
    if not ok: raise RuntimeError(why)
def version(raw):
    return re.search(r'(?m)^## Version: ([0-9]+\.[0-9]+\.[0-9]+)',raw.decode('utf-8-sig'))[1]
def safe(path):
    resolved=path.resolve()
    require(resolved==path and resolved.is_relative_to(addon) and path.parent in (addon,addon/'Art'),"Unexpected path "+str(path))
    return path
def load(ver):
    path=root/('RogueSim-'+ver+'.zip')
    with ZipFile(path) as z:
        require(not z.testzip() and len(z.namelist())==len(set(z.namelist())),"Damaged or ambiguous archive")
        data={}
        for f in z.namelist():
            require(re.fullmatch(r'RogueSim/(?:Art/[A-Za-z0-9_-]+\.tga|[A-Za-z0-9_-]+\.(?:lua|toc|md|csv)|LICENSE)',f),'Unexpected file '+f)
            data[safe(addons/f)]=z.read(f)
    require(version(data[addon/'RogueSim.toc'])==ver,'Version mismatch')
    return data
def write(path,data):
    with NamedTemporaryFile(dir=path.parent,delete=False) as t:
        temp=Path(t.name)
        t.write(data)
    try:os.replace(temp,path)
    finally:
        if temp.exists():temp.unlink()
def matches(data):
    files={p for p in addon.rglob('*') if p.is_file()}
    return files==set(data) and all(safe(p).read_bytes()==v for p,v in data.items())
def ensure_closed():
    processes=subprocess.check_output(['tasklist.exe','/fo','csv','/nh']).decode('utf8','replace')
    require(not re.search(r'(?im)^"Wow(?:Classic|T|B|_Classic)?\.exe"',processes),'WoW is open. Leave this build pending for the next run.')
def main():
    report=json.loads((root/'.ref/verified-release.json').read_text(encoding="utf-8"))
    match=re.fullmatch(r'RogueSim-(\d+\.\d+\.\d+)\.zip',report['zip'])
    require(match,'Invalid release name')
    new=match[1]
    require(hashlib.sha256((root/report['zip']).read_bytes()).hexdigest()==report['sha256'],'Unverified build')
    src=load(new)
    require(report['revision']==src[addon/'Catalog.lua'].decode('utf-8-sig').split()[4],"Wrong reference")
    for f,data in src.items():
        local=root/f.relative_to(addons)
        if not local.is_file():local=root/f.name
        require(local.read_bytes()==data,'Working files changed since verification: '+str(f))
    prior=version(safe(addon/'RogueSim.toc').read_bytes())
    backup=load(prior)
    require(matches(backup),'Local changes inside the addon. No files replaced.')
    if new==prior:
        print('Already installed and verified',new,len(src));return
    require(tuple(map(int,new.split('.')))>tuple(map(int,prior.split('.'))),'Refusing downgrade')
    require(set(backup)<=set(src),'Update would leave obsolete files')
    changed=[f for f in src if src[f]!=backup.get(f)]
    print(prior,'->',new,len(changed),'changes out of',len(src),flush=True)
    if '--apply' not in sys.argv:return
    if '--defer-in-game' in sys.argv:ensure_closed()
    touched=[]
    try:
        for path in sorted(changed,key=lambda p:p.suffix=='.toc'):
            require((not path.exists() if path not in backup else path.read_bytes()==backup[path]),'Concurrent modification')
            write(path,src[path])
            touched.append(path)
        require(matches(src),'Verification failed')
    except BaseException:
        for path in reversed(touched):
            if path in backup:write(path,backup[path])
            elif path.read_bytes()==src[path]:safe(path).unlink()
        require(matches(backup),'Check rollback')
        raise
    print('Installed and verified',new,report['revision'],len(src))
if __name__=='__main__':main()
