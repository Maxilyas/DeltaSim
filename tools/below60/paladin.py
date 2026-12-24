"""WoWSims Forever itself, asked for a Paladin of any level: the fights that tests/low_paladin.py plays again.

The reference only knows level 60. A copy of it accepts another level with the three changes of reference.py: the level, the last rank
that this level can learn, the bare character (DeltaSim/Growth.lua). The lists of priorities are its own, with the ranks of the level.
This says that both programs draw the same number from the same rules, not that the game does.

    python tools/below60/paladin.py --make <empty folder>   tests/low_paladin_refs.json again: Go, the protocol already generated in
                                                            .ref/forever (tools/setup_reference.sh). What was already played
                                                            stays; --all plays everything, a quarter of an hour on two cores
    python tests/low_paladin.py --detail                    the same fights here, technique by technique

DELTASIM_REFERENCE names another checkout of WoWSims. The characters are drawn by paladin.lua, paladin.go asks the reference."""
import argparse,json,os,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
os.chdir(root);sys.path[:0]=[str(root/'tests'),str(root/'tools'),str(here)]
import low_paladin,reference
ref=Path(os.getenv('DELTASIM_REFERENCE') or root/'.ref/forever')
REVISION='55cd345487e2d4b3d993e616439817c986850e3b'
CHANGES={**{k:reference.CHANGES[k] for k in ('sim/core/constants.go','sim/core/spelldata/ladder.go')},
 'sim/core/base_stats.go':[('import (\n','import (\n\t"os"\n\t"strconv"\n\n'),('func init() {\n\tfor class, races',"""func init() {
	if CharacterLevel < 60 {
		read := func(name string) float64 { v, _ := strconv.ParseFloat(os.Getenv(name), 64); return v }
		s := ClassBaseStats[proto.Class_ClassPaladin]
		s[stats.Strength], s[stats.Agility], s[stats.Stamina], s[stats.Intellect], s[stats.Spirit] = read("RS_STR"), read("RS_AGI"), read("RS_STA"), read("RS_INT"), read("RS_SPI")
		s[stats.Health], s[stats.AttackPower] = read("RS_HP"), read("RS_AP")
		ClassBaseStats[proto.Class_ClassPaladin] = s
		x := ExtraClassBaseStats[proto.Class_ClassPaladin]
		x[stats.Mana] = read("RS_MANA")
		ExtraClassBaseStats[proto.Class_ClassPaladin] = x
		CritPerAgiMaxLevel[proto.Class_ClassPaladin], CritPerIntMaxLevel[proto.Class_ClassPaladin] = read("RS_CRITAGI"), read("RS_CRITINT")
	}
	for class, races""")]}
def copy(folder):
    for name in ('go.mod','go.sum','sim','assets','ui/specs/paladin'):
        x=ref/name;(folder/name).parent.mkdir(parents=True,exist_ok=True)
        (shutil.copytree if x.is_dir() else shutil.copy)(x,folder/name)
    for name,pairs in CHANGES.items():
        text=(folder/name).read_text(encoding='utf8')
        for a,b in pairs:
            assert text.count(a)==1,(name,a);text=text.replace(a,b)
        (folder/name).write_text(text,encoding='utf8')
    (folder/'cmd/low').mkdir(parents=True);shutil.copy(here/'paladin.go',folder/'cmd/low/main.go')
    subprocess.run(['go','build','-tags=with_db','-o','low','./cmd/low'],cwd=folder,check=True)

# ---- the fights: what is said here, then what each one draws
ALONE=dict(noCrusader=True,noConsecration=True)
def fights():
    out=[]
    def add(kind,level,seed,hand=None,above=0,seconds=20,front=True,options={},**more):
        out.append(dict(kind=kind,level=level,seed=seed,hand=hand,foe=level+above,seconds=seconds,spread=5,front=front,options=options,**more))
    # The beta: one creature of his level, face to face, neither Judgement of the Crusader nor Consecration.
    for level in (10,14,20,25,30,35,40,45,50,55):
        for seed in range(1,5 if level%10 else 7):add('alone',level,seed,options=ALONE)
    for seed in range(7,13):add('alone',40,seed,'two',options=ALONE)
    for level in (10,20,30,40,50):
        # The whole list of a raid, from every side.
        for seed in (1,2,3):add('list',level,seed)
        for above in (1,2,3):add('list',level,3+above,above=above)
        add('list',level,7,seconds=40);add('list',level,8,above=3,seconds=40,front=False);add('list',level,9,front=False)
        add('three',level,10,count=3);add('three',level,11,options=dict(noCrusader=True),count=3)
    for level in (30,40,50):
        for seconds in (20,40):add('Holy Shock',level,1+seconds//20,seconds=seconds,options=dict(style='holy_shock'),shock=True)
    add('skill',40,1,lack=10);add('skill',40,2,above=3,lack=25);add('skill',20,3,lack=10)
    add('weaker',40,3,above=-3);add('weaker',20,4,above=-2)
    add('beast',40,5,race='Dwarf',mob=1);add('undead',40,6,mob=8);add('undead',30,2,options=ALONE,mob=8)
    add('slow hammer',50,3,'two',talents='--05233011200130');add('slow hammer',50,4,'two',options=ALONE,talents='--05233011200130')
    add('set',42,3,'two',options=ALONE,set=(163,5));add('set',58,4,'two',options=ALONE,set=(489,3))
    for weapon,level in ((2291,50),(9372,50),(12243,55),(12583,58)):add('effect',level,5,'two',options=ALONE,weapon=weapon)
    # Level 60: a Hammer of Wrath that takes time to throw, for want of the five points of Champion of the Light, a Dwarf against a beast,
    # and the pull without the Judgement of the Crusader. Alone in front of a creature of his level, then behind one of a raid.
    for points in range(5):
        for hand in ('two','one'):
            add('hammer',60,1+points,hand,champion=points);add('hammer',60,6+points,hand,above=3,seconds=40,front=False,champion=points)
    for options in ({},dict(noCrusader=True)):
        add('beast',60,1,race='Dwarf',mob=1,options=options);add('beast',60,2,above=3,seconds=40,front=False,race='Dwarf',mob=1,options=options)
    for seed,seconds in ((21,20),(25,45),(26,90)):add('pull',60,seed,'two',above=3*(seconds>20),seconds=seconds,front=seconds==20,options=dict(noCrusader=True))
    # The same pull with Holy Shock, that the beta plays from level 30 on.
    for level,seed in ((30,31),(40,32),(50,31),(50,32)):add('Holy Shock',level,seed,options=dict(ALONE,style='holy_shock'),shock=True)
    add('Holy Shock',40,33,seconds=40,options=dict(style='holy_shock',noCrusader=True),shock=True)
    for seed,options in ((32,ALONE),(33,dict(noCrusader=True))):
        add('Holy Shock',60,seed,seconds=20*(seed-31),options=dict(options,style='holy_shock'),talents='05025210221001--0523330110130035')
    return out
def draw(vm,q):
    """The character of a fight, as tests/low_paladin_refs.json keeps it."""
    lua=vm.globals().lowDraw
    race,talents,*gear=lua.draw(q['level'],q['seed'],q['hand'],q.pop('shock',None),q.get('champion'))
    gear=[list(gear[j:j+3]) for j in range(0,len(gear),3)]
    if 'set' in q:
        worn=list(lua.set(*q.pop('set'),q['level']));worn=[[worn[j],worn[j+1],0] for j in range(0,len(worn),2)]
        gear=[g for g in gear if g[0] not in {w[0] for w in worn}]+worn
    if 'weapon' in q:gear=[g for g in gear if g[0] not in (16,17)]+[[16,q.pop('weapon'),0]]
    q.pop('seed');q.pop('hand')
    return dict(dict(race=race,talents=talents,gear=sorted(gear)),**q)

# ---- what the reference calls them
RANKS={'righteous':20293,'command':20920,'crusader':20308,'strike':10333,'ground':20924,'exorcism':10314,'hammer':24239,'shock':20930}
def spells(vm,level,options):
    """For each spell that the lists name, at its last rank, the rank of this level: 1, that nobody has, when there is none."""
    ranks=vm.globals().DeltaSimPaladinRanks;out={'20271':20271 if level>=4 else 1}
    for word,last in RANKS.items():
        known=[q[1] for q in ranks[word].values() if q[2]<=level]
        out[str(last)]=known[-1] if known else 1
    # The game casts Holy Shock and deals its damage under another number.
    out['25902']={1311606:1311604,20473:25912,20929:25911,20930:25902}.get(out['20930'],1)
    for last,ids in ((10301,((7294,16),(10298,26),(10299,36),(10300,46),(10301,56))),):
        out[str(last)]=([i for i,at in ids if at<=level] or [1])[-1]
    if options.get('noConsecration'):out['20924']=1
    return out
NAMES={'other_id:OtherActionAttack tag:14':'Main Hand'}
for name,ids in {'Seal of Righteousness':(25741,25740,25739,25738,25737,25736,25735,25713),'Judgement of Righteousness':(20187,20280,20281,20282,20283,20284,20285,20286),'Seal of Command':(20424,),
 'Judgement of Command':(20425,20962,20961,20967,20968),'Holy Strike':(679,678,1866,680,2495,5569,10332,10333),'Consecration':(1280345,1280346,1280347,1280348,1280349,26573,20116,20922,20923,20924),
 'Exorcism':(879,5614,5615,10312,10313,10314),'Hammer of Wrath':(24275,24274,24239),'Holy Shock':(1311604,25912,25911,25902,1311606,20473,20929,20930)}.items():
    for i in ids:NAMES[str(i)]=name
def asked(vm,r,n,seed):
    b,d=low_paladin.sheet(vm,r)
    style='holy_shock' if r['options'].get('style')=='holy_shock' else 'default'
    return dict(Text=vm.globals().DeltaSim.exchange.fight(b,d),Apl=style,Ids=spells(vm,r['level'],r['options']),Vars={'Has assigned judgement':'false'} if r['options'].get('noCrusader') else {},
        Front=r['front'],Block=int(54*r['foe']/63+.5),Lack=r.get('lack',0),N=n,Seed=seed)
def play(vm,folder,rows,n):
    """All the fights in the reference, a level at a time: its bare character is in the environment."""
    G=vm.globals().DeltaSimGrowth;jobs=[]
    for level in sorted({r['level'] for r in rows}):
        t=G.bare('Human',level);own=[(j,r) for j,r in enumerate(rows) if r['level']==level and 'dps' not in r]
        env=dict(os.environ,RS_LEVEL=str(level),RS_STR=str(t.str),RS_AGI=str(t.agi),RS_STA=str(t.sta),RS_INT=str(t.int),RS_SPI=str(t.spi),RS_HP=str(t.hp),RS_MANA=str(t.mana),RS_AP=str(t.ap),
            RS_CRITAGI=repr(G.agility(level)),RS_CRITINT=repr(G.intellect(level)))
        for part in range(0,len(own),6):jobs.append((own[part:part+6],env,[asked(vm,r,n,1000+37*j) for j,r in own[part:part+6]]))
    def one(job):
        own,env,asks=job;name='%d_%d'%(own[0][0],len(own))
        (folder/(name+'.json')).write_text(json.dumps(asks))
        subprocess.run([str(folder/'low'),name+'.json',name+'.out'],cwd=folder,env=env,check=True)
        got=json.loads((folder/(name+'.out')).read_text())
        for (j,r),x in zip(own,got):
            assert not x.get('error'),(r,x['error'][:600])
            by={}
            for key,v in x['by'].items():
                if v[1]>0:
                    who=NAMES.get(key,'effect');by[who]=by.get(who,0)+v[1]
            r.update(dps=round(x['dps'],3),sd=round(x['sd'],2),by={k:round(v,3) for k,v in sorted(by.items(),key=lambda q:-q[1])})
        print('level %d: %d fights of %d each'%(own[0][1]['level'],len(own),n),flush=True)
    with ThreadPoolExecutor(2) as pool:list(pool.map(one,sorted(jobs,key=lambda q:-len(q[0]))))
def make(folder,n,every=False):
    folder.mkdir(parents=True,exist_ok=True)
    if not (folder/'low').exists():copy(folder)
    vm=low_paladin.load();vm.execute((here/'paladin.lua').read_text(encoding='utf8'),name='paladin.lua')
    rows=[draw(vm,q) for q in fights()]
    # A fight already played stays, unless --all asks for each of them again. Its place in the list gave it its luck.
    old=json.loads(low_paladin.REFS.read_text(encoding='utf8')) if low_paladin.REFS.exists() and not every else dict(rows=[])
    if old.get('fights')==n and REVISION in old['source']:
        for r,q in zip(rows,old['rows']):
            if {k:v for k,v in q.items() if k not in ('dps','sd','by')}==r:r.update(q)
    play(vm,folder,rows,n)
    head=dict(source='wowsims/forever %s, a copy that accepts another level (tools/below60/paladin.py)'%REVISION,fights=n)
    text=json.dumps(head)[:-1]+',"rows":[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in rows)+'\n]}\n'
    low_paladin.REFS.write_text(text,encoding='utf8',newline='\n');print(low_paladin.REFS,len(rows),'fights')
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--make',type=Path);ap.add_argument('--fights',type=int,default=60000);ap.add_argument('--all',action='store_true')
    a=ap.parse_args()
    if a.make:make(a.make.resolve(),a.fights,a.all)
    else:low_paladin.gaps(low_paladin.load(),1200,True)
