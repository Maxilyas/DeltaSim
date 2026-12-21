"""Reproducible core and UI timings against the original 0.3.0 archive."""
import os,sys,time,json,zipfile,statistics
from pathlib import Path
from lupa.lua51 import LuaRuntime
os.chdir(Path(__file__).resolve().parents[1])
def load(original):
    l=LuaRuntime(unpack_returned_tuples=True)
    z=zipfile.ZipFile("RogueSim-0.3.0.zip") if original else zipfile.ZipFile("RogueSim-0.4.0.zip")
    def read(f):return (z.read(f) if z else Path(f).read_bytes()).decode('utf-8-sig')
    l.execute(Path('tests/mock.lua').read_text(encoding="utf-8-sig").replace('DeltaSim','RogueSim').replace('DELTASIM','ROGUESIM'))
    for f in read("RogueSim/RogueSim.toc").splitlines():
        if f.endswith(".lua"):l.execute(read("RogueSim/"+f),name=f)
    l.execute("""
    print=function()end
    function profile(i,raid,mode)
     local M=RogueSimProfiles
     local b=M.preset(i,raid)
     if mode==1 then b.race="Gnome"
     elseif mode==2 then b.race="Orc"
     elseif mode==3 then b.options.expose=true;b.options.stealth=true;b.options.prioSlice=true
     elseif mode==4 then b.options.useVanishGarrote=false;b.options.useSnD=false
     elseif mode==5 then b.race="NightElf"
     elseif mode==6 then b.gear[13]=19954;b.gear[14]=21670;b.consumes[10646]=true
     elseif mode==7 then b.race="Troll"
     elseif mode==8 then b.options.ambushVanish=true;b.options.ambush=true;b.options.stealth=true
     end
     return M.build(b)
    end
    function measure(p,n)
      local r=RogueSimEngine.Run(p,n,12345)
      return r.samples
    end
    function countAPL(p)
      local old=RogueSimAPL
      local calls=0
      RogueSimAPL=function(s) calls=calls+1;return old(s) end
      measure(p,10)
      RogueSimAPL=old
      return calls/10
    end
    function compare(n)
      RogueSimDB.iterations=n
      RogueSim.simulate(false)
      local frames,first=0
      while advance() do
       frames=frames+1
       if not first and RogueSim.results then first=frames end
       assert(frames<20000)
      end
      assert(RogueSim.results[2].iterations==n)
      return frames,first or frames
    end
    """)
    return l
def run():
    old,new=load(True),load(False)
    a,b=old.globals(),new.globals()
    n=50 if '--full' in sys.argv else 4
    details=[];bad=total=0
    for mode in ([0,1,2,3,4,5,6,7,8] if '--variants' in sys.argv else [0]):
        for raid in (False,True):
            for i in range(1,15):
                if mode==8 and i not in (1,2,5,6):continue
                t=[];samples=[];calls=[]
                for g in (a,b):
                    p=g.profile(i,raid,mode)
                    assert not p.error,p.error
                    if mode==0 and '--full' in sys.argv:calls.append(g.countAPL(p))
                    start=time.perf_counter()
                    r=g.measure(p,n)
                    t.append(time.perf_counter()-start)
                    samples.append(list(r.values()))
                different=sum(abs(x-y)>1e-7 for x,y in zip(*samples))
                bad+=different;total+=n
                if different and '--quiet' not in sys.argv:print('DIFF',mode,raid,i,different,samples[0][:2],samples[1][:2],flush=True)
                details.append(dict(i=i,raid=raid,mode=mode,n=n,times=t,apl=calls,bad=different))
    x,y=[sum(q['times'][j] for q in details) for j in (0,1)]
    print('Mismatches',bad,'/',total,'seconds %.3f -> %.3f  %.2fx'%(x,y,x/y),flush=True)
    if '--full' in sys.argv:
        ui=[]
        for g in a,b:
            g.initMock()
            start=time.perf_counter();frames,first=g.compare(200)
            seconds=time.perf_counter()-start
            g.RogueSim.changed()
            t0=time.perf_counter();warm,_=g.compare(200);cached=time.perf_counter()-t0
            g.RogueSim.project.ench[16]=None
            g.RogueSim.changed()
            t0=time.perf_counter();edited,initial=g.compare(200);edit_time=time.perf_counter()-t0
            ui.append(dict(seconds=seconds,frames=frames,first=first,repeat=cached,warm=warm,edit=edited,edit_seconds=edit_time,edit_first=initial))
        print('UI',ui)
        Path('tests/speed.json').write_text(json.dumps(dict(details=details,ui=ui),indent=2))
    if '--strict' in sys.argv:assert not bad
    if '--variants' in sys.argv:Path('tests/variants.json').write_text(json.dumps(dict(total=total,bad=bad)))
if __name__=="__main__":run()
