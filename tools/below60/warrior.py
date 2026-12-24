"""WoWSims Forever itself, asked for a Warrior below level 60: the fights that tests/low_warrior.py plays again.

The reference only knows level 60. A copy of it accepts another level with two changes of reference.py, the level and the last rank
that this level can learn, then the bare character (DeltaSim/Growth.lua) and what the Warrior asks for, written below. Both programs
play one list, that of a Warrior alone in front of a creature that strikes him (warrior.apl.json). This says that both draw the same
number from the same rules, not that the game does: the logs do (tools/below60/logs.py).

    python tools/below60/warrior.py --make <empty folder>   tests/low_warrior_refs.json again: Go, the protocol already generated in
                                                            .ref/forever (tools/setup_reference.sh), ten minutes on two cores
    python tools/below60/warrior.py --make <folder> --trace 12 7 Gained   fight 7 of the stored case 12 in WoWSims, the lines with this word
    python tests/low_warrior.py --detail                    the same fights here, technique by technique

DELTASIM_REFERENCE names another checkout of WoWSims. The characters are drawn by warrior.lua, warrior.go asks the reference."""
import argparse,json,os,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
os.chdir(root);sys.path[:0]=[str(root/'tests'),str(root/'tools'),str(here)]
import low_warrior,reference
ref=Path(os.getenv('DELTASIM_REFERENCE') or root/'.ref/forever')
REVISION='55cd345487e2d4b3d993e616439817c986850e3b'
def learnt(names):
    """A technique of which he has no rank is not there at all."""
    return [('	warrior.register%s()\n'%n,'	learn(spellData.%s, warrior.register%s)\n'%(n,n)) for n in names.split()]
CHANGES={**{k:v for k,v in reference.CHANGES.items() if k in('sim/core/constants.go','sim/core/spelldata/ladder.go')},
 'sim/core/base_stats.go':[('import (\n','import (\n\t"os"\n\t"strconv"\n\n'),('func init() {\n\tfor class, races',"""func init() {
	if CharacterLevel < 60 {
		read := func(name string) float64 { v, _ := strconv.ParseFloat(os.Getenv(name), 64); return v }
		s := ClassBaseStats[proto.Class_ClassWarrior]
		s[stats.Strength], s[stats.Agility], s[stats.Stamina], s[stats.AttackPower], s[stats.Health] = read("RS_STR"), read("RS_AGI"), read("RS_STA"), read("RS_AP"), read("RS_HP")
		ClassBaseStats[proto.Class_ClassWarrior] = s
		CritPerAgiMaxLevel[proto.Class_ClassWarrior] = read("RS_CRITAGI")
	}
	for class, races""")],
 # Who is struck looks at his list after each of his own swings, as who is not.
 'sim/core/attack.go':[('	if !sim.Options.Interactive && (wa.unit.Rotation != nil) && !wa.unit.Metrics.isTanking {\n','	if !sim.Options.Interactive && (wa.unit.Rotation != nil) {\n')],
 'sim/warrior/warrior.go':[('	"github.com/wowsims/forever/sim/core/proto"\n','	"github.com/wowsims/forever/sim/core/proto"\n	"github.com/wowsims/forever/sim/core/spelldata"\n'),
  ('func (warrior *Warrior) Initialize() {\n','''func (warrior *Warrior) Initialize() {
	learn := func(ladder spelldata.Ladder, register func()) {
		if ladder.Learned() {
			register()
		}
	}
'''),
  # The list leaves these two aside, and the reference would press them as soon as they are there.
  ('	warrior.registerRecklessness()\n',''),('	warrior.registerBerserkerRage()\n',''),*learnt('Bloodrage Charge Intercept Hamstring Rend SunderArmor Cleave Overpower Slam Whirlwind Execute ThunderClap')],
 'sim/warrior/stances.go':[('spellData.TacticalMastery.ValueAt(1) +','core.TernaryFloat64(spellData.TacticalMastery.Learned(), spellData.TacticalMastery.ValueAt(1), 0) +')],
 'sim/warrior/charge.go':[('spellData.Charge.ByID(11578)','spellData.Charge.Highest()')],
 'sim/warrior/overpower.go':[('spellData.Overpower.ByID(11585)','spellData.Overpower.Highest()')],
 'sim/warrior/talents_fury.go':[('spellData.Bloodthirst.ByID(23894)','spellData.Bloodthirst.Highest()')],
 # Bloodrage comes back once a minute, and one fight follows another: RS_BLOODRAGE says how often a fight finds it ready.
 'sim/warrior/bloodrage.go':[('import (\n','import (\n\t"os"\n\t"strconv"\n\n'),('	spell := warrior.RegisterSpell(config)\n','''	spell := warrior.RegisterSpell(config)
	if share, err := strconv.ParseFloat(os.Getenv("RS_BLOODRAGE"), 64); err == nil {
		warrior.RegisterResetEffect(func(sim *core.Simulation) {
			if sim.RandomFloat("Bloodrage ready") >= share {
				spell.CD.Set(core.NeverExpires)
			}
		})
	}
''')]}
def copy(folder):
    for name in ('go.mod','go.sum','sim','assets','ui/specs/warrior'):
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
    (folder/'cmd/low').mkdir(parents=True,exist_ok=True);shutil.copy(here/'warrior.go',folder/'cmd/low/main.go')
    subprocess.run(['go','build','-tags=with_db','-o','low','./cmd/low'],cwd=folder,check=True)

# ---- the fights: what is said here, then what each one draws
def fights():
    out=[]
    def add(kind,level,seed,hand='two',way=None,above=0,seconds=20,front=True,**more):
        out.append(dict(kind=kind,level=level,seed=seed,hand=hand,way=way or ('arms' if hand!='dual' else 'fury'),foe=level+above,seconds=seconds,spread=5,front=front,**more))
    # The beta: alone in front of one creature of his level, Arms and Fury.
    for level in (10,14,20,25,30,35,38,40,45,50,55,58):
        for seed in (1,2):
            add('arms',level,seed)
            if level>=20:add('fury',level,2+seed,'dual')
        add('fury, two hands',level,5,way='fury2h')
        if level%10==0:
            add('long',level,6,seconds=40);add('long',level,7,'dual' if level>=20 else 'one','fury',seconds=40)
            add('shield',level,8,'shield');add('any talents',level,9,way='any');add('any talents',level,10,'dual' if level>=20 else 'one','any',seconds=40)
            for above in (1,2,3):add('above',level,10+above,above=above,**({} if above<3 or level<20 else dict(hand='dual')))
            # In a group: the creature looks at somebody else.
            add('behind',level,14,front=False);add('behind',level,15,'dual' if level>=20 else 'one','fury',front=False,above=2)
    for level in (30,40,50):add('three',level,16,count=3);add('three',level,17,'dual',count=3)
    add('skill',40,1,lack=(10,0));add('skill',40,2,'dual',above=3,lack=(25,8));add('skill',20,3,lack=(12,0))
    add('weaker',40,3,above=-3);add('weaker',20,4,above=-2,seconds=40)
    add('undead',40,6,mob=8,race='Undead');add('giant',44,6,mob=5)
    add('unlearned',34,2,unlearned=(11564,20658,6548,6192));add('unlearned',46,3,'dual',unlearned=(1680,2458))
    add('long cooldowns',50,2,'dual',seconds=40,options=dict(cooldowns=True),race='Troll');add('no Rend',30,3,options=dict(rend=False))
    # Weapons that do something, one of them twice as much in front (Engine.lua, faced) and one half as much, then two enchants. The
    # reference plays none under item level 40 (sim/core/item_effects.go).
    for level,id,hand,front in ((40,286430,'shield',True),(40,286430,'shield',False),(50,12791,'dual',True),(36,869,'dual',True),(42,12469,'two',True),(42,871,'dual',True),(44,2291,'two',True),(45,9478,'dual',True),(45,10626,'two',True)):
        add('weapon effect',level,18,hand,weapon=id,front=front)
    add('enchants',30,19,'dual',ench={'16':803,'17':803});add('enchants',50,20,ench={'16':1900})
    return out
def draw(vm,q):
    """The character of a fight, as tests/low_warrior_refs.json keeps it."""
    race,talents,*gear=vm.globals().lowDraw.draw(q['level'],q.pop('seed'),q.pop('hand'),q.pop('way'),q.pop('race',None))
    gear=[list(gear[j:j+3]) for j in range(0,len(gear),3)];weapon=q.pop('weapon',None)
    if weapon:gear=[g for g in gear if g[0]!=16]+[[16,weapon,0]]
    return dict(dict(race=race,talents=talents,gear=sorted(gear)),**q)

# ---- what the reference calls them
LAST=dict(heroic=11567,cleave=20569,execute=20662,rend=11574,overpower=11585,slam=11605,shout=11551,mortal=21553,thirst=23894,whirlwind=1680,charge=11578,bloodrage=2687,fury=18499,berserker=2458)
NAMES={'other_id:OtherActionAttack tag:14':'Main Hand','other_id:OtherActionAttack tag:15':'Off Hand','412609':'Deep Wounds','1310222':'Spearing Strike','12723':'Sweeping Strikes'}
def named(vm):
    out=dict(NAMES);words=dict(heroic='Heroic Strike',cleave='Cleave',execute='Execute',rend='Rend',overpower='Overpower',slam='Slam',mortal='Mortal Strike',thirst='Bloodthirst',whirlwind='Whirlwind')
    for word,name in words.items():
        for q in vm.globals().DeltaSimWarriorRanks[word].values():out[str(q[1])]=name
    return out
COUNTS=('dps','casts','hits','crits','glances','blocks','misses','dodges','parries','ticks','crits of ticks')
def asked(vm,r,n,seed,trace=()):
    b,d=low_warrior.sheet(vm,r);g=vm.globals();p=g.DeltaSimProfiles.build(b,d)
    assert not p.error,(r,p.error)
    c=g.DeltaSimEngine.Prepare(p);known=g.DeltaSimClasses.active.combat.known(p)
    ids={str(i):known[w][1] if known[w] else 1 for w,i in LAST.items()}
    ids['12328']=12328 if c.long and p.talents.deathWish else 1
    list_=json.loads((here/'warrior.apl.json').read_text(encoding='utf8'))
    if not c.long:list_['priorityList']=[q for q in list_['priorityList'] if 'autocastOtherCooldowns' not in q['action']]
    lack=r.get('lack',(0,0))
    return dict(Text=g.DeltaSim.exchange.fight(b,d),Rotation=json.dumps(list_),Ids=ids,Hidden={'Berserker Stance ON/OFF':not c.habits.zerk,'Rend ON/OFF':not c.habits.rend,'Overpower ON/OFF':not c.habits.overpower},
        Front=r['front'],Blow=2*g.DeltaSimGrowth.blows(r['foe']) if r['front'] else 0,Lack=list(lack),Rage=10*(1-.05*(p.talents.boomingVoice or 0)) if known.shout else 0,Bloodrage=repr(c.bloodShare),N=n,Seed=seed,Trace=list(trace))
def world(vm,r):
    G=vm.globals().DeltaSimGrowth;t=G.bare('Human',r['level'])
    return dict(os.environ,RS_LEVEL=str(r['level']),RS_STR=str(t.str),RS_AGI=str(t.agi),RS_STA=str(t.sta),RS_AP=str(t.ap),RS_HP=str(t.hp),RS_CRITAGI=repr(G.agility(r['level'])),RS_UNLEARNED=','.join(map(str,r.get('unlearned',()))))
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
                w=by.setdefault(names.get(key,'effect'),[0]*len(v))
                for i,q in enumerate(v):w[i]+=q
            r.update(n=a['N'],dps=round(x['dps'],3),sd=round(x['sd'],2),stats=[round(v,4) for v in x['stats']],by={k:[round(q,3) for q in v] for k,v in sorted(by.items(),key=lambda q:-q[1][0]) if v[0]>0 or v[1]>0 and k!='effect'})
        print('level %d: %d fights of %d each'%(own[0][1]['level'],len(own),asks[0]['N']),flush=True)
    with ThreadPoolExecutor(2) as pool:list(pool.map(one,sorted(jobs,key=lambda q:-len(q[0]))))
def make(folder,n,only=None):
    folder.mkdir(parents=True,exist_ok=True)
    if not (folder/'low').exists():copy(folder)
    vm=low_warrior.load();vm.execute((here/'warrior.lua').read_text(encoding='utf8'),name='warrior.lua')
    rows=[draw(vm,q) for q in fights()]
    if only:rows=[r for r in rows if r['level'] in only]
    play(vm,folder,rows,n);write(rows,folder/'part.json' if only else low_warrior.REFS)
def write(rows,out):
    head=dict(source='wowsims/forever %s, a copy that accepts another level (tools/below60/warrior.py)'%REVISION,by=COUNTS)
    text=json.dumps(head)[:-1]+',"rows":[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in rows)+'\n]}\n'
    out.write_text(text,encoding='utf8',newline='\n');print(out,len(rows),'fights')
def trace(folder,i,seed,*words):
    vm=low_warrior.load();r=low_warrior.rows()[int(i)]
    (folder/'trace.json').write_text(json.dumps([asked(vm,r,1,int(seed),words)]))
    subprocess.run([str(folder/'low'),'trace.json'],cwd=folder,env=world(vm,r),check=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--make',type=Path);ap.add_argument('--fights',type=int,default=60000);ap.add_argument('--trace',nargs='+');ap.add_argument('--only',type=int,nargs='+');ap.add_argument('--build',action='store_true')
    a=ap.parse_args()
    if a.build:build(a.make.resolve())
    if a.make and a.trace:trace(a.make.resolve(),*a.trace)
    elif a.make:make(a.make.resolve(),a.fights,a.only)
    else:low_warrior.gaps(low_warrior.load(),1200,True)
