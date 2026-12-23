"""Every piece with an effect that a Hunter or a Paladin can wear, one at a time in the reference:
tests/class_wear_refs.json.

A bow goes to the Hunter who shoots (mm), a weapon for one hand to the one who fights with two (sv_melee), a weapon for two
hands to the hybrid (sv_weave), any other piece to the first two. The Paladin wears everything with his two-handed weapon
(unsealed_wrath). One line a piece: the DPS of the buffed pre-raid fight with it, and Own, what its effects deal by
themselves, the sources that the outfit does not have. tests/class_check.py plays the same.

    python tools/class_wear.py [HUNTER PALADIN]     JOBS=2 processes at once
    python tools/class_wear.py --quiet              the pieces whose effect is said to change nothing, in .ref/class/quiet.json
    python tools/class_wear.py --open               those whose effect is said not to be counted, in .ref/class/open.json

Needs the bench of tools/setup_reference.sh (CLASS_BENCH names another). The fights stay in .ref/class: only the missing ones
are played again."""
import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tests'));os.chdir(ROOT)
FIGHTS=2000
# The places of the game, as the reference numbers them (ItemSlot).
PLACE={1:0,2:1,3:2,15:3,5:4,9:5,10:6,6:7,7:8,8:9,11:10,13:12,16:14,17:15,18:16}
# Below this level the reference leaves most effects of weapons asleep: without an effect there, the piece is left out.
LOW=40
def pieces(token,which=''):
    import modules
    rows=json.loads(modules.load(token).eval('''(function()
local I,db,M,D=DeltaSimItems,DeltaSimCatalog,DeltaSimProfiles,DeltaSimClasses.active.combat;local t={}
for id,i in pairs(db.items) do local d=I.items[id];local plays=(d and ((d.procs and #d.procs>0) or d.onUse) or D.read[id] or D.low[id] or D.grip[id]) and true or false
 if not i.leveling and ("WHICH"=="open" and M.partialItem(id) or "WHICH"~="open" and (i.effects or plays) and plays==("WHICH"=="") and not M.partialItem(id)) then
  local slot;for _,s in ipairs({16,17,18,1,2,3,15,5,9,10,6,7,8,11,13}) do if M.fits(i,s) then slot=s;break end end
  if slot then t[#t+1]=string.format('{"id":%d,"slot":%d,"two":%s,"level":%d}',id,slot,tostring(i.hand==4),DeltaSimLevels[id] or 60) end
 end end
return "["..table.concat(t,",").."]" end)()'''.replace('WHICH',which)))
    for x in sorted(rows,key=lambda x:x['id']):
        # Nothing goes in the other hand beside his two-handed weapon.
        if token=='PALADIN':builds=() if x['slot']==17 else ('unsealed_wrath',)
        elif x['slot']==18:builds=('mm',)
        elif x['slot'] in (16,17):builds=('sv_weave',) if x['two'] else ('sv_melee',)
        else:builds=('mm','sv_melee')
        for b in builds:yield dict(x,token=token,build=b)
def play(x):
    """One piece in the reference. The other pieces and the enchant of its place stay."""
    out=ROOT/'.ref/class'/('%s_%d.json'%(x['build'],x['id']))
    if not out.exists():
        bench=os.getenv('CLASS_BENCH') or str(ROOT/'.ref/bin/class_bench')
        env=dict(os.environ,RS_TRIALS=str(FIGHTS),RS_ONLY=x['build'],RS_WEAR='%d:%d'%(PLACE[x['slot']],x['id']),RS_OUT=str(out)+'.new')
        for k in ('RS_PETS','RS_TARGETS','RS_VARIATION','RS_READY'):env.pop(k,None)
        subprocess.run([bench],cwd=ROOT/'.ref/forever',env=env,check=True,capture_output=True)
        os.replace(str(out)+'.new',out)
    return x,json.loads(out.read_text(encoding='utf-8'))[0]
def main():
    which=next((a[2:] for a in sys.argv[1:] if a in ('--quiet','--open')),'');words=[a for a in sys.argv[1:] if not a.startswith('--')]
    (ROOT/'.ref/class').mkdir(parents=True,exist_ok=True)
    base={x['Name']:x for x in json.loads((ROOT/'tests/combat_refs.json').read_text(encoding='utf-8')) if x['GearName']=='pre' and x['Buffed'] and x['Duration']==180}
    worn={(b,i.get('id')) for b,x in base.items() for i in x['Gear']['items']} # a piece of the outfit itself would be worn twice
    todo=[x for token in ('HUNTER','PALADIN') if token in words or not words for x in pieces(token,which)
          if (x['build'],x['id']) not in worn and (not which or x['level']>=LOW)]
    rows=[]
    with ThreadPoolExecutor(int(os.getenv('JOBS') or 2)) as pool:
        for x,s in pool.map(play,todo):
            assert s['Revision']==base[s['Name']]['Revision'] and s['N']==FIGHTS
            own=sum(a[1] for k,a in s['Actions'].items() if k not in base[s['Name']]['Actions'])
            if x['level']<LOW and own<.05:continue
            rows.append(dict(Token=x['token'],Name=s['Name'],Slot=x['slot'],Id=x['id'],DPS=round(s['DPS'],3),Own=round(own,3),N=s['N'],Revision=s['Revision']))
    (ROOT/('.ref/class/%s.json'%which if which else 'tests/class_wear_refs.json')).write_text('[\n'+',\n'.join(map(json.dumps,rows))+'\n]\n',encoding='utf-8',newline='\n')
    print(len(rows),'pieces')
if __name__=='__main__':main()
