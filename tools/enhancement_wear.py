"""Every piece with an effect that a Shaman who strikes can wear, one at a time in the reference:
tests/enhancement_wear_refs.json.

Each takes its place in the buffed pre-raid fight of 180 s. A piece of the left hand goes with an axe for one hand, since his
own weapon takes both. One line a piece: the DPS of the fight, and Own, what its effects deal by themselves, the sources that
the outfit does not have. python tests/enhancement_check.py wear plays the same.

    python tools/enhancement_wear.py                4,000 fights a piece, ten minutes
    python tools/enhancement_wear.py --quiet        the pieces whose effect is said to change nothing, in .ref/class
    python tools/enhancement_wear.py --open         those whose effect is said not to be counted, in .ref/class

Needs the bench of tools/setup_reference.sh (ENHANCEMENT_BENCH names another)."""
import json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tests'));os.chdir(ROOT)
from enhancement_check import AXE,PLACE,TOKEN
FIGHTS=int(os.getenv('RS_TRIALS') or 4000)
# Below this level the reference leaves most effects of weapons asleep: without an effect there, the piece is left out.
LOW=40
def pieces(which=''):
    import modules
    return json.loads(modules.load(TOKEN).eval('''(function()
local I,db,M,D=DeltaSimItems,DeltaSimCatalog,DeltaSimProfiles,DeltaSimClasses.active.combat;local t={}
for id,i in pairs(db.items) do local d=I.items[id];local plays=(d and ((d.procs and #d.procs>0) or d.onUse) or D.read[id] or D.low[id]) and true or false
 if not i.leveling and ("WHICH"=="open" and M.partialItem(id) or "WHICH"~="open" and (i.effects or plays) and plays==("WHICH"=="") and not M.partialItem(id)) then
  local slot;for _,s in ipairs({16,17,18,1,2,3,15,5,9,10,6,7,8,11,13}) do if M.fits(i,s) then slot=s;break end end
  if slot then t[#t+1]=string.format('{"id":%d,"slot":%d,"level":%d,"one":%s}',id,slot,DeltaSimLevels[id] or 60,tostring(slot==16 and i.hand~=4)) end
 end end
return "["..table.concat(t,",").."]" end)()'''.replace('WHICH',which)))
def played(groups,out):
    """The cases of the bench for these outfits, by the name of each: slot:piece,slot:piece."""
    env=dict(os.environ,RS_TRIALS=str(FIGHTS),RS_WEAR=';'.join(groups),RS_OUT=str(out))
    for k in ('RS_KIND','RS_TARGETS','RS_VARIATION','RS_CASE','RS_STATE','RS_TALENTS','RS_TRACE'):env.pop(k,None)
    subprocess.run([os.getenv('ENHANCEMENT_BENCH') or str(ROOT/'.ref/bin/enhancement_bench')],cwd=ROOT/'.ref/forever',env=env,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return {x['GearName']:x for x in json.loads(out.read_text(encoding='utf-8'))}
def main():
    which=next((a[2:] for a in sys.argv[1:] if a in ('--quiet','--open')),'')
    where=ROOT/'.ref/class';where.mkdir(parents=True,exist_ok=True)
    # The enchant of his weapon is for two hands: one for a single hand goes without it, as the addon would leave it out.
    def group(x):return ('%d:%d,-%d:0,'%(PLACE[16],AXE,PLACE[16]) if x['slot']==17 else '-%d:0,'%PLACE[16] if x['one'] else '')+'%d:%d'%(PLACE[x['slot']],x['id'])
    todo=[x for x in sorted(pieces(which),key=lambda x:x['id']) if not which or x['level']>=LOW]
    bare,axe='14:%d'%played(['12:0'],where/'one.json')['12:0']['Gear']['items'][14]['id'],'-14:0,14:%d'%AXE
    got=played([bare,axe]+[group(x) for x in todo],where/'enhancement.json')
    rows=[]
    for x in todo:
        s,plain=got[group(x)],got[axe if x['slot']==17 else bare]
        own=sum(a[1] for k,a in s['Actions'].items() if k not in plain['Actions'])
        if x['level']<LOW and own<.05:continue
        rows.append(dict(Slot=x['slot'],Id=x['id'],DPS=round(s['DPS'],3),Own=round(own,3),Gain=round(s['DPS']-plain['DPS'],3),N=s['N'],Revision=s['Revision']))
    (where/('enhancement_%s.json'%which) if which else ROOT/'tests/enhancement_wear_refs.json').write_text('[\n'+',\n'.join(map(json.dumps,rows))+'\n]\n',encoding='utf-8',newline='\n')
    print(len(rows),'pieces')
if __name__=='__main__':main()
