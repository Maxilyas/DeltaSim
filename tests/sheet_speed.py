"""Time the same modified character in 0.4.0 (pair) and 0.5.0 (single sheet)."""
import json,sys,time,zipfile,os
from pathlib import Path
from lupa.lua51 import LuaRuntime

os.chdir(Path(__file__).resolve().parents[1])
def run(legacy):
    archive=zipfile.ZipFile("RogueSim-0.4.0.zip") if legacy else zipfile.ZipFile("RogueSim-0.5.0.zip")
    def read(name):
        return (archive.read("RogueSim/"+name) if archive else (Path("RogueSim")/name).read_bytes()).decode('utf-8-sig')
    l=LuaRuntime(unpack_returned_tuples=True)
    l.execute(Path('tests/mock.lua').read_text(encoding="utf-8-sig").replace('DeltaSim','RogueSim').replace('DELTASIM','ROGUESIM'))
    for name in read('RogueSim.toc').splitlines():
        if name.endswith('.lua'):l.execute(read(name),name=name)
    l.execute('''
    print=function()end;initMock()
    local s=RogueSim
    s.replace(RogueSimProfiles.preset(2,true))
    s.tab=1;s.Draw();RogueSimDB.iterations=200
    local old=RogueSimEngine.RunIteration
    calls=0
    RogueSimEngine.RunIteration=function(c) calls=calls+1;return old(c) end
    function sim()
     s.simulate(false,true)
     local n,first=0
     while advance() do
      n=n+1
      if s.results and not first then first=n end
     end
     local r=s.results[2] or s.results
     assert(r.iterations==200)
     return n,first,r.dps,calls
    end
    ''')
    rows=[]
    for j in range(2):
        l.globals().calls=0
        start=time.perf_counter()
        frames,first,dps,calls=l.globals().sim()
        rows.append(dict(frames=frames,first=first,dps=dps,calls=calls,seconds=time.perf_counter()-start))
    return rows
pairs=[run(x) for x in (True,False)]
assert abs(pairs[0][0]['dps']-pairs[1][0]['dps'])<.0000001
assert [r['calls'] for pair in pairs for r in pair]==[400,0,200,0]
print(pairs)
Path('tests/sheet-speed.json').write_text(json.dumps(pairs,indent=2))

