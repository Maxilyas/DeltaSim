"""Area bonuses ("biomes"): data, statistics and fights against WoWSims, texts and saved settings.

The references come from tools/area_bench.go (tests/area_refs.json). `python tests/areas.py` checks the
statistics and the interface functions. Add a number of fights, for example 1000, to compare the damage,
and --save to keep the result in tests/area_results.json. --zip <archive> tests the packaged files."""
import json,math,re,sys
from pathlib import Path
import modules,ui
sys.path.insert(0,'tools')

refs=json.loads(Path('tests/area_refs.json').read_text(encoding='utf-8'))
SLOTS=[1,2,3,15,5,9,10,6,7,8,11,12,13,14,16,17,18]
CLASSES=('ROGUE','HUNTER','PALADIN')
vms={token:modules.load(token) for token in CLASSES}
presets={}
def sheet(token,name):
    """The buffed pre-raid preparation of tools/area_bench.go."""
    vm=vms[token];g=vm.globals();M=g.DeltaSimProfiles
    if token=='ROGUE':return M.preset(3,True)
    index=next(i for i,b in g.DeltaSimClasses.active.builds.items() if b.style==name and b.tier=='pre')
    return M.preset(index,True,'Human')
def profile(ref):
    vm=vms[ref['Class']];g=vm.globals();M=g.DeltaSimProfiles;db=g.DeltaSimCatalog
    b=sheet(ref['Class'],ref['Name'])
    for position,item in (ref['Gear'] or {}).items():
        slot=SLOTS[int(position)]
        i=db['items'][item]
        # A row of another class: WoWSims wears anything, DeltaSim only what the class lists.
        if not i or not M.fits(i,slot):return None
        b.gear[slot]=item
        if 11<=slot<=14:b.ench[slot]=None
    if ref['Flask']:
        for id in list(b.consumes.keys()):
            if db.consumes[id].kind==db.consumes[ref['Flask']].kind:b.consumes[id]=None
        b.consumes[ref['Flask']]=True
    target=M.copy(M.target)
    if ref['Areas']:target.biomes=vm.table_from({a:True for a in ref['Areas']})
    if ref['Zone']:target.zone=ref['Zone']
    p=M.build(b,vm.table_from(dict(duration=180,durationVariation=0,target=target)))
    assert not p.error,p.error
    return p
