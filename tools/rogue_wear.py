"""Every piece with an effect or a weapon skill that a Rogue can wear, one at a time in the reference:
tests/rogue_wear_refs.json.

Three ways to play (tools/rogue_bench.go): Hemorrhage with a player's own talents and swords, two weapons with Slice and
Dice, and Mutilate. A weapon goes in each hand, a set comes piece by piece up to each of its steps, an enchant or an oil
takes the place of the outfit's. One line a change: the DPS of the whole fight, and Own, what its effects deal by
themselves, the sources that the outfit does not have. tests/rogue_check.py plays the same.

    python tools/rogue_wear.py [hemo combat mutilate]    one process, or JOBS=3, at the lowest priority

Needs the bench of tools/setup_reference.sh. The fights stay in .ref/rogue: only the missing ones are played again."""
import json,os,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tests'));os.chdir(ROOT)
# An effect of its own is known within two or three per cent after 800 fights, a whole fight within 0.15 %. The outfits are
# compared with every change: they get far more. Fights already played with a larger number are kept.
FIGHTS,OUTFIT,LOOK,CHUNK=int(os.getenv('FIGHTS') or 800),8000,60,6
BUILDS=('hemo','combat','mutilate')
# The places of the game, as the reference numbers them (ItemSlot).
PLACE={1:0,2:1,3:2,15:3,5:4,9:5,10:6,6:7,7:8,8:9,11:10,12:11,13:12,14:13,16:14,17:15,18:16}
# Below this level the reference leaves most effects of weapons asleep: a few fights tell, the piece is left out.
LOW=40
# Demonslaying and Dismantle need their enemy: demons, mechanicals. Nobody knows how often Grand Crusader (7940) starts.
MOBS={912:2,7210:7}
# Three sets count more against humanoids (6).
HUMANOIDS={161:3,261:2,2099:4}
OILS=(3824,3829)      # Shadow Oil and Frost Oil: the other stones and oils only give statistics
FACTS='''(function()
local I,db,M=DeltaSimItems,DeltaSimCatalog,DeltaSimProfiles
local human={[161]=true,[261]=true,[2099]=true}
-- What the engine plays by the number of the piece (Extras.lua), and a drink that only weakens: nobody touches it.
local also={[867]=true,[21190]=true,[22268]=true,[278264]=true,[278501]=true,[15873]=true,[272438]=true}
local out={items={},sets={},enchants={}}
for id,i in pairs(db.items) do local d=I.items[id] or {}
 if ((d.procs and #d.procs>0) or d.onUse or i.skills or also[id]) and not M.partialItem(id) then
  local mob,family=0,0;for _,p in ipairs(d.procs or {}) do mob=p.mob or mob;family=p.family or p.onlyFamily or family end
  for _,s in ipairs({16,17,18,1,2,3,15,5,9,10,6,7,8,11,13}) do if M.fits(i,s) then
   local q=d.procs and #d.procs==1 and d.procs[1]
   local plain=s>15 and s<18 and q and q.kind=="damage" and q.magic and not (q.dot or q.aura or q.wears or q.torture or q.harmfulCast or q.hears~="weapon" or d.onUse or i.skills)
   out.items[#out.items+1]=string.format('{"id":%d,"slot":%d,"dagger":%s,"level":%d,"mob":%d,"family":%d,"plain":%s}',id,s,tostring(i.wt=="Dagger"),DeltaSimLevels[id] or 60,mob,family,tostring(plain or false))
   if s~=16 then break end
  end end
 end end
for id in pairs(db.setSteps) do
 local d=I.sets[id] or {bonuses={}}
 local own,steps={},{};for i,x in pairs(db.items) do if x.set==id then
  for _,s in ipairs({16,17,1,2,3,15,5,9,10,6,7,8,11,13}) do if M.fits(x,s) then own[#own+1]=string.format('[%d,%d,%s]',s,i,tostring(x.wt=="Dagger"));break end end end end
 for n in pairs(d.bonuses) do steps[#steps+1]=n end
 if #own>0 and (#steps>0 or human[id]) then out.sets[#out.sets+1]=string.format('{"id":%d,"pieces":[%s],"steps":[%s]}',id,table.concat(own,","),table.concat(steps,",")) end end
for id in pairs(I.enchants) do if id~=7940 then out.enchants[#out.enchants+1]=tostring(id) end end
local t={};for k,v in pairs(out) do t[#t+1]=string.format('"%s":[%s]',k,table.concat(v,",")) end
return "{"..table.concat(t,",").."}" end)()'''
def changes(vm,builds=BUILDS):
    """Name, change: everything that is played, a build after the other."""
    facts=json.loads(vm.eval(FACTS));out={}
    for b in builds:
        out[b]=dict(Build=b)
        for x in sorted(facts['items'],key=lambda x:(x['slot'],x['id'])):
            if b=='mutilate' and x['slot'] in (16,17) and not x['dagger']:continue
            c=dict(Build=b,Wear={str(PLACE[x['slot']]):x['id']})
            if x['mob']:c['Mob']=x['mob']
            if x['family']:c['Family']=x['family']
            out['%s-%d.%d'%(b,x['slot'],x['id'])]=dict(c,level=x['level'],plain=x['plain'])
        for x in sorted(facts['sets'],key=lambda x:x['id']):
            places={}
            for slot,item,dagger in sorted(x['pieces']):
                # Mutilate asks for two daggers. A second weapon, ring or trinket takes the other place.
                if slot==16 and b=='mutilate' and not dagger:break
                if slot in (11,13,16) and slot in places:slot+=1
                places.setdefault(slot,item)
            else:
                order=sorted(places.items());wear=lambda n:dict(Build=b,Wear={str(PLACE[s]):i for s,i in order[:n]},Set=[x['id'],n])
                for n in sorted(x['steps']):
                    if n<=len(order):out['%s-set%d.%d'%(b,x['id'],n)]=wear(n)
                n=HUMANOIDS.get(x['id'])
                if n:out['%s-set%d.%dh'%(b,x['id'],n)]=dict(wear(n),Mob=6)
        for hand in (16,17):
            for e in sorted(map(int,facts['enchants'])):
                c=dict(Build=b,Enchant={str(PLACE[hand]):e})
                if e in MOBS:c['Mob']=MOBS[e]
                out['%s-%de%d'%(b,hand,e)]=c
            for e in OILS:out['%s-%do%d'%(b,hand,e)]=dict(Build=b,Stone={str(PLACE[hand]):e})
    return out
def play(names,wanted,n):
    """A few changes in the reference, one file each. The kernel shares the processor by session: the lowest one."""
    folder=ROOT/'.ref/rogue';bench=os.getenv('ROGUE_BENCH') or str(ROOT/'.ref/bin/rogue_bench')
    todo=[k for k in names if played(k)<n]
    if not todo:return
    ask,back=folder/('ask%d'%(hash(todo[0])%10**9)),folder/('back%d'%(hash(todo[0])%10**9))
    ask.write_text(json.dumps([{k:v for k,v in wanted[t].items() if k not in ('level','Set','plain')} for t in todo]),encoding='utf-8')
    subprocess.run([bench],cwd=ROOT/'.ref/forever',env=dict(os.environ,RS_TRIALS=str(n),RS_LIST=str(ask),RS_OUT=str(back)),check=True,capture_output=True)
    for k,x in zip(todo,json.loads(back.read_text(encoding='utf-8'))):(folder/('%s.%d.json'%(k,n))).write_text(json.dumps(x),encoding='utf-8')
    ask.unlink();back.unlink()
def played(name):
    """The largest number of fights in the folder for a change, the few of the first look apart."""
    return max([int(f.name.split('.')[-2]) for f in (ROOT/'.ref/rogue').glob(name+'.*.json') if f.name.rsplit('.',2)[0]==name] or [0])
def answer(name,n=None):
    n=n or played(name)
    f=ROOT/'.ref/rogue'/('%s.%d.json'%(name,n))
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() and (n>LOOK or name) else None
def own(x,base):
    """What a change adds by itself: the sources that the outfit does not have. A finisher on other combo points (11300/1) is no new one."""
    known={k.split('/')[0] for k in base['Actions'] if '/' in k}
    return sum(v[0] for k,v in x['Actions'].items() if k not in base['Actions'] and k.split('/')[0] not in known)
def plain(x):
    """A weapon whose effect is a single spell of magic damage: the same few lines play it in every way to play."""
    return x.get('plain')
def asleep(name,x):
    """A weapon too low for the reference to simulate its effect."""
    if x.get('level',60)>=LOW:return False
    few,base=answer(name,LOOK),answer(x['Build'],LOOK)
    return few is not None and own(few,base)==0 and not set(few['Auras'])-set(base['Auras'])
def rows(wanted):
    """The lines of the file, for every change whose fights are there."""
    for k,x in wanted.items():
        a=answer(k) if played(k)>LOOK else None;base=a and answer(x['Build'])
        if not base:continue
        row={q:a[q] for q in ('Build','Wear','Enchant','Stone','Mob','Family') if q in a}
        if 'Set' in x:row['Set']=x['Set']
        yield dict(row,DPS=round(a['DPS'],3),Own=round(own(a,base),3) if k!=x['Build'] else 0,Stats=[round(v,6) for v in a['Stats']],N=a['N'],Revision=a['Revision'])
def main():
    import modules
    try:Path('/proc/self/autogroup').write_text('15')
    except OSError:pass
    (ROOT/'.ref/rogue').mkdir(parents=True,exist_ok=True)
    builds=[a for a in sys.argv[1:] if a in BUILDS] or BUILDS;wanted=changes(modules.load('ROGUE'),builds)
    def every(names,n):
        names=list(names);jobs=int(os.getenv('JOBS') or 1)
        with ThreadPoolExecutor(jobs) as pool:
            for k,_ in enumerate(pool.map(lambda c:play(c,wanted,n),[names[i:i+CHUNK] for i in range(0,len(names),CHUNK)])):print(n,'fights:',min(len(names),(k+1)*CHUNK),'/',len(names),flush=True)
    every([k for k,x in wanted.items() if k in builds or x.get('level',60)<LOW],LOOK)
    kept=[k for k,x in wanted.items() if not asleep(k,x)]
    print(len(wanted),'changes,',len(wanted)-len(kept),'asleep in the reference',flush=True)
    # The outfits first, then one way to play after the other, and the simplest effects at the end.
    every(builds,OUTFIT)
    for simple in (False,True):
        for b in builds:every([k for k in kept if wanted[k]['Build']==b and k!=b and bool(plain(wanted[k]))==simple],FIGHTS)
    if set(builds)!=set(BUILDS):return
    lines=list(rows(wanted))
    (ROOT/'tests/rogue_wear_refs.json').write_text('[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in lines)+'\n]\n',encoding='utf-8',newline='\n')
    print(len(lines),'changes written')
if __name__=='__main__':main()
