"""The Hunter at every level."""
import argparse,json,math,statistics as st,sys
from pathlib import Path
import modules
REFS=Path('tests/low_hunter_refs.json')
LUA=r'''
local M,C,E,db=DeltaSimProfiles,DeltaSimCharacter,DeltaSimEngine,DeltaSimCatalog
low={}
-- The sheet of a recorded fight and its settings.
function low.sheet(level,race,talents,at)
 return {gear={},ench={},suffix={},talents=C.ParseTalentString(talents) or {},buffs={},consumes={},stones={},poisons={},options={pet="PetNone",style="mm"},race=race,level=level,at=at,warnings={},name="low"}
end
function low.settings(seconds,spread,level,armor)
 return {duration=seconds,durationVariation=spread,rates={},target={level=level,armor=armor}}
end
function low.play(b,d,n,seed)
 local p=M.build(b,d)
 if p.error then return p.error end
 local r=E.Run(p,n,seed)
 local out={}
 for name,a in pairs(r.abilities) do out[#out+1]=string.format("%s|%.17g|%.6g",name,a.dps,a.casts/n) end
 return r.dps,r.stdev,table.concat(out,";")
end
'''
def load(jit=False):
    if jit:
        import lupa.luajit21 as J
        keep=modules.LuaRuntime;modules.LuaRuntime=J.LuaRuntime
        try:vm=modules.load('HUNTER')
        finally:modules.LuaRuntime=keep
    else:vm=modules.load('HUNTER')
    vm.execute('DeltaSimArmory.extend()');vm.execute(LUA,name='tests/low_hunter.py')
    return vm
def sheet(vm,r):
    """The character of a recorded fight and its settings, as the engine takes them."""
    low=vm.globals().low
    b=low.sheet(r['level'],r['race'],r['talents'],r['level'])
    for slot,id,suffix in r['gear']:
        b.gear[slot]=id
        if suffix:b.suffix[slot]=suffix
    for k,v in r['options'].items():b.options[k]=v
    if r.get('lack'):b.lack=vm.table_from({16:r['lack'][0],17:r['lack'][1],18:r['lack'][2]})
    d=low.settings(r['seconds'],r['spread'],r['foe'],vm.globals().DeltaSimGrowth.creature(r['foe']))
    d.target.front=r['front'] or None;d.target.block=1
    if r.get('mob'):d.target.mob=r['mob']
    if r.get('count'):d.target.count=r['count']
    return b,d
