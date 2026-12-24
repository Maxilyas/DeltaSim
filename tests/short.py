"""The fights of a button: Solo, Dungeon and the opening of a raid. Every published build of every class beside WoWSims.

    python tests/short.py                    every class, a minute and a half
    python tests/short.py PRIEST DRUID.cat   only these
    python tests/short.py --refs             plays them again in WoWSims (.ref/bin/any_bench) and writes tests/short_refs.json
    python tests/short.py --refs ROGUE       only those of this class

The long fight of a raid has its own comparisons (check, casters, warrior_check). A short one shows what they hide: what is ready at the
pull, what runs out before the end, the creature of his own level that no spell misses. WoWSims uses two trinkets of one cooldown in the
order of their slots: here too (UseOrder.lua). Alone, a creature looks at who strikes it: WoWSims puts him in front of a target that
parries and blocks, but that never strikes him and whose shield takes nothing. Here too: tests/low_warrior.py plays its blows."""
import json,math,statistics as st,sys
from pathlib import Path
import any_check,parallel
REFS=Path('tests/short_refs.json')
FIGHTS={'solo':(3,1500),'burst':(4,900),'dungeon':(2,700)} # the number of the scenario (Insights.lua), the fights played here
LUA='''
DeltaSimUseOrder.sort=function() end
local S,M,C=DeltaSim,DeltaSimProfiles,anyCases
function short(i,k)
 local d={duration=180,durationVariation=5,rates={},target=M.copy(M.target)}
 S.insights.scenario(d,k)
 local creature=DeltaSimCreatures and DeltaSimCreatures[d.target.level]
 if creature then d.target.armor=creature.armor end
 if d.target.front then d.target.strikes,d.target.block=false,0 end
 -- The creature looks at the pet of a Hunter. The text has no word for that, and WoWSims plays his pet from behind (tests/low_hunter.py has it
 -- in front).
 if not S.context.strikes() then d.target.front=nil end
 local b=M.preset(i,true,C.races[1])
 local p=M.build(b,d);assert(not p.error,p.error)
 return p,b,d
end
function text(i,k) local p,b,d=short(i,k);return S.exchange.fight(b,d),C.style(b,p) end
function play(i,k,n) local r=DeltaSimEngine.Run(short(i,k),n,77);return r.dps,r.stdev end
'''
def load(token):
    vm=any_check.load(token);vm.execute(LUA,name='tests/short.py');return vm
def refs(only,fights=20000):
    rows,texts=[],[];order=any_check.CLASSES
    for token in only or order:
        vm=load(token);g=vm.globals()
        for i in g.anyCases.builds.values():
            for fight,(k,_) in FIGHTS.items():
                text,style=g.text(i,k);texts.append(dict(Token=token.split('.')[0],Style=style,Text=text));rows.append(dict(token=token,build=i,fight=fight))
    for row,x in zip(rows,any_check.reference(texts,fights,'short')):
        assert not x['Error'],(row,x['Error'][:200])
        row.update(dps=round(x['DPS'],3),sd=round(x['SD'],2))
    revision=__import__('subprocess').run(['git','rev-parse','HEAD'],cwd='.ref/forever',capture_output=True,text=True).stdout.strip()
    if only:
        old=json.loads(REFS.read_text(encoding='utf-8'));assert old['fights']==fights and revision in old['source'],'every class: another revision'
        rows=sorted(rows+[r for r in old['rows'] if r['token'] not in only],key=lambda r:order.index(r['token']))
    REFS.write_text('{"source":"WoWSims Forever %s (MIT)","fights":%d,"rows":[\n%s\n]}\n'%(revision,fights,',\n'.join(json.dumps(r) for r in rows)),encoding='utf-8')
    print(len(rows),'fights written')
def compare(token,detail=False):
    """Each gap within a per cent and a half, those of a class together within eight tenths, chance taken away."""
    data=json.loads(REFS.read_text(encoding='utf-8'));vm=load(token);g=vm.globals();by={}
    rows=[r for r in data['rows'] if r['token']==token];assert rows,token
    assert {r['build'] for r in rows}==set(g.anyCases.builds.values()),(token,'other builds: python tests/short.py --refs')
    for r in rows:
        k,n=FIGHTS[r['fight']];dps,sd=g.play(r['build'],k,n)
        gap=100*(dps/r['dps']-1);chance=100*math.hypot(sd/n**.5,r['sd']/data['fights']**.5)/r['dps'];by.setdefault(r['fight'],[]).append((gap,chance))
        if detail or abs(gap)>=1.5+3*chance:print('%s %d %s: WoWSims %.1f, here %.1f, %+.2f %% (chance %.2f)'%(token,r['build'],r['fight'],r['dps'],dps,gap,chance))
        assert abs(gap)<1.5+3*chance,(token,r['build'],r['fight'],gap,chance)
    said=[]
    for fight,l in by.items():
        mean=st.mean(x for x,_ in l);chance=math.hypot(*(c for _,c in l))/len(l)
        assert abs(mean)<.8+3*chance,(token,fight,mean,chance)
        said.append('%s %+.2f %% (%.2f at most)'%(fight,mean,max(abs(x) for x,_ in l)))
    print('%s, %d builds: %s OK'%(token,len(by['solo']),', '.join(said)))
if __name__=='__main__':
    only=[a for a in sys.argv[1:] if a in any_check.CLASSES]
    if '--refs' in sys.argv:refs(only);sys.exit()
    parallel.run('short',[('compare',(t,'--detail' in sys.argv)) for t in only or any_check.CLASSES])
