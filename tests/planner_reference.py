"""Independent WoWSims checks for one enchant, item effects, pairs and encounter presets."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
from check import runtime
refs=json.loads(Path("tests/reference_planner.json").read_text(encoding="utf-8"))
def run(j):
    vm=runtime()
    g=vm.globals()
    for name in ('tests/mock.lua','DeltaSim/Growth.lua','DeltaSim/UI.lua','DeltaSim/Texts.lua','DeltaSim/Modes.lua','DeltaSim/Loot.lua','DeltaSim/Insights.lua','DeltaSim/Encounter.lua','DeltaSim/Biomes.lua'):
        vm.execute(Path(name).read_text(encoding='utf8'),name=name)
    g.mockEvent("ADDON_LOADED","DeltaSim")
    m=g.DeltaSimProfiles
    b=m.preset(3,True)
    if j<4:
        g.DeltaSim.insights.preset(j+1)
        # In the addon a scenario lasts five seconds more or less, and a player alone has the monster in front of him. This reference
        # knows neither: its fights last exactly so long, from behind. tests/short.py compares both sides with the rules of the addon.
        if j:g.DeltaSimDB.durationVariation,g.DeltaSimDB.target.front=0,False
    if j==4:b.ench[16]=803
    swaps={5:{17:12590},6:{14:23041},7:{14:21180},8:{14:19954},9:{10:226828,7:226827},10:{16:17068,17:12590},11:{16:19019}}
    for slot,item in swaps.get(j,{}).items():
        assert m.equip(b,slot,item) is True
    p=m.build(b,g.DeltaSimDB)
    assert not p.error and len(p.warnings)==0
    ref=refs[j]
    for k,target in dict(ap=ref["Stats"][14],agi=ref["Stats"][1],hit=ref["Pseudo"][12],spellHit=ref["Pseudo"][13]).items():
        assert abs(getattr(p,k if k!="agi" else "agility")-target)<1e-6,(j,k,target)
    r=g.DeltaSimEngine.Run(p,ref['N'],12345)
    row=dict(name=ref['Name'],n=ref['N'],go=ref['Dps'],lua=r.dps,pct=(r.dps/ref['Dps']-1)*100)
    print(j,row,flush=True)
    return row
with ThreadPoolExecutor(5) as pool:
    rows=list(pool.map(run,range(12)))
assert len(refs)==len(rows)==12 and all(q["n"]==1000 and abs(q["pct"])<2 for q in rows)
Path("tests/planner_comparison.json").write_text(json.dumps(rows,indent=2)+"\n",encoding="utf8")
