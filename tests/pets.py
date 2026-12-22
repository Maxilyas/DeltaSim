"""Compare single-target Beast Mastery with each WoWSims pet family."""
import json,os,statistics,sys
from pathlib import Path
import modules
from check import luck

vm=modules.load("HUNTER")
g=vm.globals()
module=g.DeltaSimClasses.active
M=g.DeltaSimProfiles
data=json.loads(Path("tests/pet_refs.json").read_text(encoding="utf-8"))
assert len(data)==19 and set(module.families.keys())=={x['Pet'] for x in data}
rows=[]
n=500 if '--save' in sys.argv else int(os.getenv("RS_SAMPLES",100))
for x in data:
    key=x['Pet']
    b=M.preset(3,True,"Human")
    b.options.pet=key
    p=M.build(b,vm.table_from({'duration':180,'durationVariation':0}))
    r=g.DeltaSimEngine.Run(p,n,luck(key))
    pet_names={'Pet Attack'}|{a.name for a in module.petSkills.values()}
    native=sum(v[1] for k,v in x['Actions'].items() if '/' in k and not k.startswith('Hawk '))
    lua=sum(v.dps for k,v in r.abilities.items() if k in pet_names)
    error=100*(r.dps/x['DPS']-1)
    pet_error=100*(lua/native-1)
    print(f'{key:15s} {error:+5.1f}%  pet {lua:.1f} vs {native:.1f} {pet_error:+5.1f}%')
    rows.append(dict(name=module.families[key].name,key=key,go=x['DPS'],lua=r.dps,pet=lua,ref=native,error=error,
        petError=pet_error,n=n,wowN=x['N'],revision=x["Revision"]))
print('mean absolute error',statistics.mean(abs(row['error']) for row in rows))
if '--save' in sys.argv:
    assert all(x["wowN"]==500 and abs(x["error"])<7 for x in rows)
    Path('tests/pet_results.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
