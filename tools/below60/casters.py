"""WoWSims Forever itself, asked for a class that casts below level 60: what mage.py, warlock.py, priest.py, shaman.py and druid.py share.

The reference only knows level 60. A copy of it accepts another level with two changes of reference.py, the level and the last rank that
this level can learn, then the bare character (DeltaSim/Growth.lua) and what each class ties to its last ranks. Both programs play one
list, that of the beta: what real players cast at one creature (docs/AVANT-60.md). A small gap says that both draw the same number from the
same rules. It says nothing of the game: the logs do (tools/below60/logs.py).

    python tools/below60/<class>.py --make <empty folder>   its stored fights again: Go, the protocol already generated in .ref/forever
                                                            (tools/setup_reference.sh). What was already played stays; --all plays
                                                            everything, a quarter of an hour on two cores
    python tools/below60/<class>.py --make <folder> --trace 12 7 Casting   fight 7 of the stored case 12 in WoWSims, the lines with this word

DELTASIM_REFERENCE names another checkout of WoWSims. The characters are drawn by casters.lua, casters.go asks the reference."""
import argparse,json,os,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
os.chdir(root);sys.path[:0]=[str(root/'tests'),str(root/'tools'),str(here)]
import low_casters,reference
ref=Path(os.getenv('DELTASIM_REFERENCE') or root/'.ref/forever')
REVISION='55cd345487e2d4b3d993e616439817c986850e3b'
def changes(name,more={}):
    """What the copy changes for one class: the bare character comes from the environment, then `more`."""
    return {**{k:reference.CHANGES[k] for k in ('sim/core/constants.go','sim/core/spelldata/ladder.go')},
     'sim/core/base_stats.go':[('import (\n','import (\n\t"os"\n\t"strconv"\n\n'),('func init() {\n\tfor class, races',"""func init() {
	if CharacterLevel < 60 {
		read := func(name string) float64 { v, _ := strconv.ParseFloat(os.Getenv(name), 64); return v }
		s := ClassBaseStats[proto.Class_ClassNAME]
		s[stats.Strength], s[stats.Agility], s[stats.Stamina], s[stats.Intellect], s[stats.Spirit] = read("RS_STR"), read("RS_AGI"), read("RS_STA"), read("RS_INT"), read("RS_SPI")
		s[stats.Health], s[stats.AttackPower] = read("RS_HP"), read("RS_AP")
		ClassBaseStats[proto.Class_ClassNAME] = s
		x := ExtraClassBaseStats[proto.Class_ClassNAME]
		x[stats.Mana] = read("RS_MANA")
		ExtraClassBaseStats[proto.Class_ClassNAME] = x
		CritPerAgiMaxLevel[proto.Class_ClassNAME], CritPerIntMaxLevel[proto.Class_ClassNAME] = read("RS_CRITAGI"), read("RS_CRITINT")
	}
	for class, races""".replace('NAME',name))],**more}
def copy(folder,own):
    for name in ('go.mod','go.sum','sim','assets','ui/specs/'+own.NAME.lower()):
        x=ref/name;(folder/name).parent.mkdir(parents=True,exist_ok=True)
        (shutil.copytree if x.is_dir() else shutil.copy)(x,folder/name)
    for name,pairs in own.CHANGES.items():
        text=(folder/name).read_text(encoding='utf8')
        for a,b in pairs:
            assert text.count(a)==1,(name,a);text=text.replace(a,b)
        (folder/name).write_text(text,encoding='utf8')
    build(folder)
def build(folder):
    (folder/'cmd/low').mkdir(parents=True,exist_ok=True);shutil.copy(here/'casters.go',folder/'cmd/low/main.go')
    subprocess.run(['go','build','-tags=with_db','-o','low','./cmd/low'],cwd=folder,check=True)

# ---- the lists, in the words of the reference
def const(v):return {'const':{'val':v}}
def spell(i,**more):return {'spellId':{'spellId':i,**more}}
def compare(op,left,right):return {'cmp':{'op':op,'lhs':left,'rhs':const(right) if isinstance(right,str) else right}}
def every(*l):
    l=[x for x in l if x];return l[0] if len(l)==1 else {'and':{'vals':l}}
def either(*l):return {'or':{'vals':list(l)}}
def no(x):return {'not':{'val':x}}
def soon(i,rank):return compare('OpLe',{'spellTimeToReady':spell(i,rank=rank)},'200ms')
def aura(i,late=False):return {'auraId':{'spellId':i},**({'includeReactionTime':True} if late else {})}
def stacks(i,late=False,**who):return {'auraNumStacks':{**who,**aura(i,late)}}
def remains(op,seconds):return compare(op,{'remainingTime':{}},'%gs'%seconds)
class List:
    """A list that the wand ends, `finishing` seconds before the creature dies. waits: what a wand in hand would keep from leaving at once."""
    def __init__(self,armed,finishing):self.lines,self.armed=[],armed;self.late=remains('OpGt',finishing) if finishing>0 else None
    def cast(self,i,when=None):
        # The wand is never queued behind a cast (core/spell_queueing.go): when it ends the creature, everything else has to stop.
        when=every(self.late,when) if self.late or when else None
        if i:self.lines.append({'action':{**({'condition':when} if when else {}),'castSpell':spell(i)}})
    def channel(self,i,cut=None):
        self.lines.append({'action':{**({'condition':self.late} if self.late else {}),'channelSpell':{**spell(i),**({'interruptIf':cut} if cut else {})}}})
    def wand(self,waits=(),ends=False):
        """ends: it ends the creature and does nothing before, even without mana."""
        # It costs no turn: without a condition the reference would take it in hand behind every instant and in the middle of a channel. It
        # would also go on shooting through a long spell queued for the end of its cooldown.
        if not self.armed or ends and not self.late:return
        alone=[either(compare('OpGt',{'spellTimeToReady':spell(i)},'400ms'),compare('OpLt',{'currentMana':{}},{'spellCurrentCost':spell(i)})) for i in waits if i]
        if alone and self.late:alone=[either(no(self.late),every(*alone))]
        if ends:alone.append(no(self.late))
        self.lines.append({'action':{'condition':every({'gcdIsReady':{}},*alone),'channelSpell':{**spell(5019),'interruptIf':const('true')}}})
    def text(self,first=None):
        before=[{'action':{'castSpell':spell(first)},'doAtValue':{'math':{'op':'OpMul','lhs':{'spellCastTime':spell(first)},'rhs':const('-1')}}}] if first else []
        return json.dumps({'type':'TypeAPL','prepullActions':before,'priorityList':self.lines})

# ---- the fights
def draw(vm,q):
    """The character of a fight, as the stored fights keep it."""
    race,talents,*gear=vm.globals().lowDraw.draw(q['level'],q['seed'],q['tree'],q['way'],q.pop('bare',None),q.pop('ahead',None))
    q.pop('seed');q.pop('way')
    return dict(dict(race=race,talents=talents,gear=sorted(list(gear[j:j+3]) for j in range(0,len(gear),3))),**q)
def asked(vm,own,r,n,seed):
    low=vm.globals().low;b,d=low_casters.sheet(vm,r)
    ids,style,finishing,armed,talents=low.ranks(b,d);ids={k:int(v) for k,v in (q.split(':') for q in ids.split())}
    ranks={w:1+[q[1] for q in l.values()].index(ids[w]) for w,l in vm.globals().DeltaSimCasterRanks.items() if w in ids and w!='wands'}
    text=own.rotation(ids=ids,style=style,armed=armed,finishing=finishing,talents={w:int(n) for w,n in (q.split(':') for q in talents.split())},options=r['options'],ranks=ranks,level=r['level'])
    said=vm.globals().DeltaSim.exchange.fight(b,d)
    if hasattr(own,'said'):said=own.said(said,ids)
    return dict(Text=said,Rotation=text,Lack=r.get('lack',0),N=n,Seed=seed,**own.extra(ids))
def world(vm,r):
    G=vm.globals().DeltaSimGrowth;level=r['level'];t=G.bare('Human',level)
    return dict(os.environ,RS_LEVEL=str(level),RS_STR=str(t.str),RS_AGI=str(t.agi),RS_STA=str(t.sta),RS_INT=str(t.int),RS_SPI=str(t.spi),RS_HP=str(t.hp),RS_MANA=str(t.mana),RS_AP=str(t.ap),
        RS_CRITAGI=repr(G.agility(level)),RS_CRITINT=repr(G.intellect(max(10,level))),RS_UNLEARNED=','.join(map(str,r.get('missing',()))))
STATS=(3,13,2,30,5,6,7,8,10,11) # Intellect, Spirit, Stamina, mana, spell damage, arcane, fire, frost, nature, shadow
def play(vm,own,folder,rows,n):
    """All the fights in the reference, a level and its missing ranks at a time: they are in the environment."""
    names=own.names(vm);worlds={};jobs=[]
    for j,r in enumerate(rows):
        if 'dps' not in r:worlds.setdefault((r['level'],tuple(r.get('missing',()))),[]).append((j,r))
    for (level,_),mine in worlds.items():
        for part in range(0,len(mine),5):jobs.append((mine[part:part+5],world(vm,mine[0][1]),[asked(vm,own,r,n*20//r['seconds'],1000+37*j) for j,r in mine[part:part+5]]))
    def one(job):
        mine,env,asks=job;name='%d_%d'%(mine[0][0],len(mine))
        (folder/(name+'.json')).write_text(json.dumps(asks))
        subprocess.run([str(folder/'low'),name+'.json',name+'.out'],cwd=folder,env=env,check=True)
        got=json.loads((folder/(name+'.out')).read_text())
        for (j,r),x,q in zip(mine,got,asks):
            assert not x.get('error'),(r,x['error'][:600])
            by={}
            for key,v in x['by'].items():
                who=names.get(key)
                if not who:
                    if v[1]>0:who='other '+key
                    else:continue
                w=by.setdefault(who,[0.]*5)
                # A tick is damage, never a cast of its own. The missiles of a Mage are cast one by one here as in the addon.
                for k,a in enumerate((v[1],0 if key.endswith('/1') and who!='Shoot' or key in getattr(own,'FIRED',()) else v[0],v[2],v[3],v[6])):w[k]+=a
            s,p=x['stats'],x['pseudo']
            r.update(n=q['N'],dps=round(x['dps'],3),sd=round(x['sd'],2),by={k:[round(a,4) for a in v] for k,v in sorted(by.items(),key=lambda q:-q[1][0])},stats=[round(s[i],4) for i in STATS]+[round(p[13],4),round(p[15],4),round(p[19]*(1+s[19]/1000),5),round(s[31],3),round(s[29],2),s[12]])
        print('level %d: %d fights'%(mine[0][1]['level'],len(mine)),flush=True)
    with ThreadPoolExecutor(2) as pool:list(pool.map(one,sorted(jobs,key=lambda q:-len(q[0]))))
def machine(own):
    vm=low_casters.load(own.NAME.upper());vm.execute((here/'casters.lua').read_text(encoding='utf8'),name='casters.lua');return vm
def make(own,folder,n,every_=False):
    folder.mkdir(parents=True,exist_ok=True)
    if not (folder/'low').exists():copy(folder,own)
    vm=machine(own);rows=[draw(vm,q) for q in own.fights()];file=low_casters.refs(own.NAME.upper())
    # A fight already played stays, unless --all asks for each of them again. Its place in the list gave it its luck.
    old=json.loads(file.read_text(encoding='utf8')) if file.exists() and not every_ else dict(rows=[])
    if old.get('fights')==n and REVISION in old['source']:
        for r,q in zip(rows,old['rows']):
            if {k:v for k,v in q.items() if k not in ('dps','sd','by','n','stats')}==r:r.update(q)
    play(vm,own,folder,rows,n)
    head=dict(source='wowsims/forever %s, a copy that accepts another level (tools/below60/%s.py)'%(REVISION,own.NAME.lower()),fights=n)
    text=json.dumps(head)[:-1]+',"rows":[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in rows)+'\n]}\n'
    file.write_text(text,encoding='utf8',newline='\n');print(file,len(rows),'fights')
def trace(own,folder,i,seed,*words):
    vm=machine(own);r=json.loads(low_casters.refs(own.NAME.upper()).read_text(encoding='utf8'))['rows'][int(i)];q=asked(vm,own,r,1,int(seed));q['Trace']=list(words)
    (folder/'trace.json').write_text(json.dumps([q]))
    subprocess.run([str(folder/'low'),'trace.json','/dev/null'],cwd=folder,env=world(vm,r),check=True)
def main(own):
    ap=argparse.ArgumentParser(description=own.__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--make',type=Path);ap.add_argument('--fights',type=int,default=60000);ap.add_argument('--all',action='store_true');ap.add_argument('--trace',nargs='+')
    a=ap.parse_args()
    if a.make and a.trace:trace(own,a.make.resolve(),*a.trace)
    elif a.make:make(own,a.make.resolve(),a.fights,a.all)
    else:low_casters.gaps(low_casters.load(own.NAME.upper()),own.NAME.upper(),1200,True)
