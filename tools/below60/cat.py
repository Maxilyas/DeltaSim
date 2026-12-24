"""WoWSims Forever itself, asked for a Druid who fights as a cat below level 60: the fights that tests/low_cat.py plays again.

The reference only knows level 60. A copy of it accepts another level with two changes of reference.py, the level and the last rank
that this level can learn, then the bare character (DeltaSim/Growth.lua) and the Faerie Fire of his level. Both programs play the only
list of its page (ui/specs/druid/feralcat/apls/adaptive.apl.siml) from the moment when he is on the creature. This says that both draw
the same number from the same rules, not that the game does: the logs do (tools/below60/logs.py).

    python tools/below60/cat.py --make <empty folder>       tests/low_cat_refs.json again: Go, the protocol already generated in
                                                            .ref/forever (tools/setup_reference.sh), ten minutes on two cores
    python tools/below60/cat.py --make <folder> --trace 12 7 Rip    fight 7 of the stored case 12 in WoWSims, the lines with this word
    python tests/low_cat.py --detail                        the same fights here, technique by technique

DELTASIM_REFERENCE names another checkout of WoWSims. The characters are drawn by cat.lua, cat.go asks the reference."""
import argparse,json,os,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
os.chdir(root);sys.path[:0]=[str(root/'tests'),str(root/'tools'),str(here)]
import low_cat as low,reference
ref=Path(os.getenv('DELTASIM_REFERENCE') or root/'.ref/forever')
REVISION='55cd345487e2d4b3d993e616439817c986850e3b'
CHANGES={**{k:v for k,v in reference.CHANGES.items() if k in('sim/core/constants.go','sim/core/spelldata/ladder.go')},
 'sim/core/base_stats.go':[('import (\n','import (\n\t"os"\n\t"strconv"\n\n'),('func init() {\n\tfor class, races',"""func init() {
	if CharacterLevel < 60 {
		read := func(name string) float64 { v, _ := strconv.ParseFloat(os.Getenv(name), 64); return v }
		s := ClassBaseStats[proto.Class_ClassDruid]
		s[stats.Strength], s[stats.Agility], s[stats.Stamina], s[stats.Intellect], s[stats.Spirit] = read("RS_STR"), read("RS_AGI"), read("RS_STA"), read("RS_INT"), read("RS_SPI")
		s[stats.Health], s[stats.AttackPower] = read("RS_HP"), read("RS_AP")
		ClassBaseStats[proto.Class_ClassDruid] = s
		x := ExtraClassBaseStats[proto.Class_ClassDruid]
		x[stats.Mana] = read("RS_MANA")
		ExtraClassBaseStats[proto.Class_ClassDruid] = x
		CritPerAgiMaxLevel[proto.Class_ClassDruid], CritPerIntMaxLevel[proto.Class_ClassDruid] = read("RS_CRITAGI"), read("RS_CRITINT")
	}
	for class, races""")],
 # What weakens a target has the rank of level 60: this one has his.
 'sim/core/buffs/debuffs_auto_gen.go':[('var faerieFireSpell = spelldata.MustFind(9907)','var faerieFireSpell = spelldata.Ranked(770, 778, 9749, 9907).Highest()')],
 # A passive that the trainer teaches at level 32.
 'sim/druid/druid.go':[('	druid.registerPoised()\n','	if core.CharacterLevel >= 32 {\n		druid.registerPoised()\n	}\n')]}
def copy(folder):
    for name in ('go.mod','go.sum','sim','assets','ui/specs/druid'):
        x=ref/name;(folder/name).parent.mkdir(parents=True,exist_ok=True)
        (shutil.copytree if x.is_dir() else shutil.copy)(x,folder/name)
    for name,pairs in CHANGES.items():
        text=(folder/name).read_text(encoding='utf8')
        for a,b in pairs:
            assert text.count(a)==1,(name,a,text.count(a));text=text.replace(a,b)
        (folder/name).write_text(text,encoding='utf8')
    for x in (folder/'sim').rglob('*_test.go'):x.unlink()
    build(folder)
def build(folder):
    (folder/'cmd/low').mkdir(parents=True,exist_ok=True);shutil.copy(here/'cat.go',folder/'cmd/low/main.go')
    subprocess.run(['go','build','-tags=with_db','-o','low','./cmd/low'],cwd=folder,check=True)

# ---- the fights: what is said here, then what each one draws
def fights():
    out=[]
    def add(kind,level,seed,hand='two',way='claw',above=0,seconds=20,front=True,**more):
        out.append(dict(kind=kind,level=level,seed=seed,hand=hand,way=way,foe=level+above,seconds=seconds,spread=5,front=front,**more))
    # The beta: alone in front of one creature of his level.
    for level in (20,21,22,24,26,28,30,32,34,36,38,40,42,44,46,48,50,52,54,56,58):
        add('alone',level,1);add('alone',level,2,'staff')
        if level%10==0:
            add('alone',level,3,'one')
            add('long',level,5,seconds=40);add('long',level,6,'one',seconds=40)
            add('any talents',level,7,way='any');add('any talents',level,8,'staff','any',seconds=40);add('any talents',level,9,way='any',above=1)
            for above in (1,2,3):add('above',level,9+above,above=above)
            # In a group: the creature looks at somebody else, and Shred strikes.
            add('behind',level,13,'staff','shred',front=False);add('behind',level,14,way='shred',front=False,above=2,seconds=40);add('behind',level,15,front=False)
    for level in (30,45):add('three',level,16,count=3);add('three',level,17,way='shred',front=False,count=3)
    # Other habits: a target that bleeds, one that cannot, no Rip, no Rake, no Faerie Fire, beside the creature.
    for level,options in ((26,dict(bleeding=True)),(36,dict(bloodless=True)),(47,dict(bloodless=True)),(33,dict(noRip=True)),(44,dict(noRake=True)),(22,dict(noFaerie=False)),(27,dict(noFaerie=False)),(51,dict(noFaerie=True)),(42,dict(noShift=True)),(35,dict(place='side')),(57,dict(place='side'))):add('habits',level,18,options=options)
    add('weaker',40,3,above=-3);add('weaker',24,4,above=-2,seconds=40)
    add('unlearned',34,2,unlearned=(1823,22568,3029,778));add('unlearned',55,3,unlearned=(9830,9904,9894,22828,9849,9907))
    return out
def draw(vm,q):
    """The character of a fight, as tests/low_cat_refs.json keeps it."""
    race,talents,*gear=vm.globals().lowDraw.draw(q['level'],q.pop('seed'),q.pop('hand'),q.pop('way'),q.pop('race',None))
    return dict(dict(race=race,talents=talents,gear=sorted(list(gear[j:j+3]) for j in range(0,len(gear),3))),**q)

# ---- what the reference calls them
LAST=dict(claw=9850,shred=9830,rake=9904,rip=9896,bite=22829,ravage=9867,faerie=9907,innervate=29166)
def named(vm):
    out={'other_id:OtherActionAttack tag:14':'Paw','other_id:OtherActionAttack tag:1':'Paw'};words=dict(claw='Claw',shred='Shred',rake='Rake',rip='Rip',bite='Ferocious Bite',ravage='Ravage')
    for word,name in words.items():
        for q in vm.globals().DeltaSimStrikeRanks[word].values():out[str(int(q[1]))]=name
    return out
COUNTS=('dps','casts','hits','crits','glances','blocks','misses','dodges','parries','ticks','crits of ticks')
def asked(vm,r,n,seed,trace=()):
    b,d=low.sheet(vm,r);g=vm.globals();p=g.DeltaSimProfiles.build(b,d)
    assert not p.error,(r,p.error)
    c=g.DeltaSimEngine.Prepare(p);known=c.known;o=r.get('options',{})
    ids={str(i):int(known[w][1]) if known[w] else 1 for w,i in LAST.items()}
    ids['31018']=1
    if not p.talents.shiftingPower:ids['1322605']=1
    # A line that he leaves out goes, and nothing else: the others still ask how long his bleeds last.
    drop=[] if c.long else ['autocastOtherCooldowns','1259799']
    drop+=[word for option,word in (('noRip','Ripdue'),('noRake','Rakedue'),('noShift','ShiftingPowerready'),('noFaerie','"castSpell":{"spellId":{"spellId":%d'%ids[str(LAST['faerie'])])) if (c.noFaerie if option=='noFaerie' else o.get(option))]
    return dict(Text=g.DeltaSim.exchange.fight(b,d),Ids=ids,Drop=drop,Front=p.options.place=='front',N=n,Seed=seed,Trace=list(trace))
def world(vm,r):
    G=vm.globals().DeltaSimGrowth;t=G.bare('Human',r['level']);level=r['level']
    return dict(os.environ,RS_LEVEL=str(level),RS_STR=str(t.str),RS_AGI=str(t.agi),RS_STA=str(t.sta),RS_INT=str(t.int),RS_SPI=str(t.spi),RS_HP=str(t.hp),RS_MANA=str(t.mana),RS_AP=str(t.ap),
        RS_CRITAGI=repr(G.agility(level)),RS_CRITINT=repr(G.intellect(level)),RS_UNLEARNED=','.join(map(str,r.get('unlearned',()))))
def play(vm,folder,rows,n):
    """All the fights in the reference, a level at a time: its bare character is in the environment."""
    jobs=[];names=named(vm);worlds={}
    for j,r in enumerate(rows):worlds.setdefault((r['level'],tuple(r.get('unlearned',()))),[]).append((j,r))
    for own in worlds.values():
        for part in range(0,len(own),5):jobs.append((own[part:part+5],world(vm,own[0][1]),[asked(vm,r,n*20//r['seconds'],1000+37*j) for j,r in own[part:part+5]]))
    def one(job):
        own,env,asks=job;name='%d_%d'%(own[0][0],len(own))
        (folder/(name+'.json')).write_text(json.dumps(asks))
        subprocess.run([str(folder/'low'),name+'.json',name+'.out'],cwd=folder,env=env,check=True)
        got=json.loads((folder/(name+'.out')).read_text())
        for (j,r),x,a in zip(own,got,asks):
            assert not x.get('error'),(r,x['error'][:900])
            by={}
            for key,v in x['by'].items():
                who=names.get(key)
                if not who:
                    if v[0]<=0:continue
                    who='other '+key
                w=by.setdefault(who,[0]*len(v))
                for i,q in enumerate(v):w[i]+=q
            r.update(n=a['N'],dps=round(x['dps'],3),sd=round(x['sd'],2),stats=[round(v,4) for v in x['stats']],by={k:[round(q,3) for q in v] for k,v in sorted(by.items(),key=lambda q:-q[1][0]) if v[0]>0})
        print('level %d: %d fights of %d each'%(own[0][1]['level'],len(own),asks[0]['N']),flush=True)
    with ThreadPoolExecutor(2) as pool:list(pool.map(one,sorted(jobs,key=lambda q:-len(q[0]))))
def machine():
    vm=low.load();vm.execute((here/'cat.lua').read_text(encoding='utf8'),name='cat.lua');return vm
def make(folder,n,only=None):
    folder.mkdir(parents=True,exist_ok=True)
    if not (folder/'low').exists():copy(folder)
    vm=machine();rows=[draw(vm,q) for q in fights()]
    if only:rows=[r for r in rows if r['level'] in only]
    play(vm,folder,rows,n);write(rows,folder/'part.json' if only else low.REFS)
def write(rows,out):
    head=dict(source='wowsims/forever %s, a copy that accepts another level (tools/below60/cat.py)'%REVISION,by=COUNTS)
    text=json.dumps(head)[:-1]+',"rows":[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in rows)+'\n]}\n'
    out.write_text(text,encoding='utf8',newline='\n');print(out,len(rows),'fights')
def trace(folder,i,seed,*words):
    vm=low.load();r=low.rows()[int(i)]
    (folder/'trace.json').write_text(json.dumps([asked(vm,r,1,int(seed),words)]))
    subprocess.run([str(folder/'low'),'trace.json'],cwd=folder,env=world(vm,r),check=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--make',type=Path);ap.add_argument('--fights',type=int,default=60000);ap.add_argument('--trace',nargs='+');ap.add_argument('--only',type=int,nargs='+');ap.add_argument('--build',action='store_true')
    a=ap.parse_args()
    if a.build:build(a.make.resolve())
    if a.make and a.trace:trace(a.make.resolve(),*a.trace)
    elif a.make:make(a.make.resolve(),a.fights,a.only)
    else:low.gaps(low.load(),1200,True)
