"""Every piece with an effect that a Warrior can wear, one at a time in the reference: tests/warrior_wear_refs.json.

One line a piece: the build that wears it (two weapons, or one with two hands), its place and its number, the DPS of the
buffed pre-raid fight with it, and Own, what its effects deal by themselves. tests/warrior_check.py wear plays the same.
Needs the bench of tools/setup_reference.sh. The fights stay in .ref/wear: only the missing ones are played again."""
import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tests'));os.chdir(ROOT)
FIGHTS=4000
# The places of the game, as the reference numbers them (ItemSlot).
PLACE={1:0,2:1,3:2,15:3,5:4,9:5,10:6,6:7,7:8,8:9,11:10,13:12,16:14,17:15,18:16}
# Without its proc or its use here: the reference leaves the effects of low weapons asleep.
LOW=40
def pieces():
    import modules
    rows=modules.load('WARRIOR').eval('''(function()
local I,db,M=DeltaSimItems,DeltaSimCatalog,DeltaSimProfiles;local t={}
for id,d in pairs(I.items) do local i=db.items[id]
 if i and ((d.procs and #d.procs>0) or d.onUse) and not M.partialItem(id) then
  local slot;for _,s in ipairs({16,17,18,1,2,3,15,5,9,10,6,7,8,11,13}) do if M.fits(i,s) then slot=s;break end end
  if slot then t[#t+1]=string.format('{"id":%d,"slot":%d,"two":%s,"level":%d}',id,slot,tostring(i.hand==4),DeltaSimLevels[id] or 60) end
 end end
return "["..table.concat(t,",").."]" end)()''')
    return sorted(json.loads(rows),key=lambda x:x['id'])
def play(x):
    """One piece in the reference. The other pieces and the enchant of its place stay."""
    out=ROOT/'.ref/wear'/('%d.json'%x['id'])
    if not out.exists():
        bench=os.getenv('WARRIOR_BENCH') or str(ROOT/'.ref/bin/warrior_bench')
        env=dict(os.environ,RS_TRIALS=str(FIGHTS),RS_ONLY='fury_2h' if x['two'] else 'fury',RS_WEAR='%d:%d'%(PLACE[x['slot']],x['id']),RS_OUT=str(out))
        subprocess.run([bench],cwd=ROOT/'.ref/forever',env=env,check=True,capture_output=True)
    return x,json.loads(out.read_text(encoding='utf-8'))[0]
def main():
    (ROOT/'.ref/wear').mkdir(parents=True,exist_ok=True)
    base={x['Name']:x for x in json.loads((ROOT/'tests/warrior_refs.json').read_text(encoding='utf-8')) if x['GearName']=='pre' and x['Buffed'] and x['Duration']==180}
    rows=[]
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for x,s in pool.map(play,pieces()):
            assert s['Revision']==base[s['Name']]['Revision'] and s['N']==FIGHTS
            own=sum(dps for k,(_,dps) in s['Actions'].items() if k not in base[s['Name']]['Actions'])
            if x['level']<LOW and own<.05:continue
            rows.append(dict(Name=s['Name'],Slot=x['slot'],Id=x['id'],DPS=round(s['DPS'],3),Own=round(own,3),N=s['N'],Revision=s['Revision']))
    (ROOT/'tests/warrior_wear_refs.json').write_text('[\n'+',\n'.join(map(json.dumps,rows))+'\n]\n',encoding='utf-8',newline='\n')
    print(len(rows),'pieces')
if __name__=='__main__':main()
