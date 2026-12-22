"""Run against the addon files with Lua 5.1. Use --jit for fast statistical comparisons."""
import sys,json,time,math,os,zlib
from pathlib import Path
if '--jit' in sys.argv:
    from lupa.luajit21 import LuaRuntime
else:
    from lupa.lua51 import LuaRuntime
root=Path(__file__).resolve().parents[1]
os.chdir(root)
def luck(*case):
    """The seed of a case. Profiles that share a seed share their luck (docs/MOTEUR.md): independent cases take
    different ones, otherwise the luck of a single seed moves every error of a table in the same direction.
    The variants of one profile keep the same seed: their differences are what the table compares."""
    return 12345+zlib.crc32("/".join(map(str,case)).encode())%900000
def runtime():
    l=LuaRuntime(unpack_returned_tuples=True)
    # The words of the profiles, in French as in the other tests.
    l.execute('function GetLocale() return "frFR" end')
    for f in ('Language','Texts','TextsEN','Data','Items','Catalog','Sources','Areas','Presets','Gear','Armory','Character','Profiles','Rotation','Engine','Abilities','Extras'):
        path=root/'DeltaSim'/(f+'.lua')
        if path.exists():l.execute(path.read_text(encoding='utf8'),name=f)
    # A weapon that changes hands asks which class holds it (Profiles.lua): these comparisons are the Rogue's.
    l.execute('DeltaSimClasses=DeltaSimClasses or {active={key="ROGUE"},keys={"ROGUE"}}')
    return l
def run(which):
    l=runtime();g=l.globals();M=g.DeltaSimProfiles
    rows=[]
    for j in ('','_raid'):
        data=json.loads(Path('tests/reference'+j+'.json').read_text(encoding='utf8'))
        for i,r in enumerate(data,1):
            if which and i not in which:continue
            b=M.preset(i,bool(j)); p=M.build(b)
            valid=M.validTalents(b.talents)
            if valid!=True:print('invalid',valid)
            assert not p.error,p.error
            if len(p.warnings):print('warnings',list(p.warnings.values()))
            a,q=r['Stats'],r['Pseudo']; diff={}
            for key,expect in dict(strength=a[0],agility=a[1],ap=a[14],hit=q[12],spellHit=q[13],crit=q[14],spellCrit=q[15],expertise=q[27],armorPen=a[20],flatPhysicalDamage=a[37],hasteMult=1+q[20]/100).items():
                actual=p[key]
                if key=='crit' and p.mh.type in ['Dagger','Fist']: actual+=p.talents.HackAndSlash or 0
                if abs(actual-expect)>1e-5:diff[key]=round(actual-expect,3)
            out=[i,j,r['Name'],diff]
            if n:
                res=g.DeltaSimEngine.Run(p,n,luck(r["Name"],j))
                out+=['%.2f | %.2f | %+.2f%%'%(res.dps,r['Dps'],100*(res.dps/r['Dps']-1))]
                rows.append(dict(name=r['Name'],raid=bool(j),stats=diff,n=n,dps=res.dps,sd=res.stdev,wow=r['Dps'],wowSD=r['SD'],wowN=r['N']))
                if '--detail' in sys.argv:
                    print('lua',sorted((k,round(v.casts or 0,1),round(v.dps,2)) for k,v in res.abilities.items()))
                    print('ref',[(k,round(v[0],1),round(v[1],2)) for k,v in r['Actions'].items() if v[0] or v[1]])
            print(*out,flush=True)
    return rows
def finish(rows,which):
    if n and not which and '--save' in sys.argv:
        Path('tests/comparison.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    if '--strict' in sys.argv:
        assert all(not x['stats'] and abs(x['dps']/x['wow']-1)<.02 for x in rows) and len(rows)==28
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 0
    which=[int(i) for i in sys.argv[2:] if i.isdigit()]
    if '--parallel' in sys.argv and n and not which:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(7) as workers:
            parts=list(workers.map(lambda i:run([i]),range(1,15)))
        rows=[part[j] for j in (0,1) for part in parts]
    else:rows=run(which)
    finish(rows,which)
