"""WoWSims Forever itself, asked for a Shaman who strikes below level 60: the fights that tests/low_enhancement.py plays again.

The reference only knows level 60. A copy of it accepts another level with two changes of reference.py, the level and the last rank
that this level can learn, then the bare character (DeltaSim/Growth.lua) and what the Shaman asks for, written below. Both programs
play one list, that of a Shaman alone in front of a creature that strikes him (ShamanStrikes.lua, solo). This says that both draw the
same number from the same rules, not that the game does: the logs do (tools/below60/logs.py).

    python tools/below60/enhancement.py --make <empty folder>   tests/low_enhancement_refs.json again: Go, the protocol already generated
                                                                in .ref/forever (tools/setup_reference.sh), ten minutes on two cores
    python tools/below60/enhancement.py --make <folder> --trace 12 7 Gained   fight 7 of the stored case 12 in WoWSims, the lines with
                                                                this word
    python tests/low_enhancement.py --detail                    the same fights here, technique by technique

DELTASIM_REFERENCE names another checkout of WoWSims. The characters are drawn by enhancement.lua, enhancement.go asks the reference."""
import argparse,json,os,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
os.chdir(root);sys.path[:0]=[str(root/'tests'),str(root/'tools'),str(here)]
import low_enhancement as low,reference
ref=Path(os.getenv('DELTASIM_REFERENCE') or root/'.ref/forever')
REVISION='55cd345487e2d4b3d993e616439817c986850e3b'
CHANGES={**{k:v for k,v in reference.CHANGES.items() if k in('sim/core/constants.go','sim/core/spelldata/ladder.go')},
 'sim/core/base_stats.go':[('import (\n','import (\n\t"os"\n\t"strconv"\n\n'),('func init() {\n\tfor class, races',"""func init() {
	if CharacterLevel < 60 {
		read := func(name string) float64 { v, _ := strconv.ParseFloat(os.Getenv(name), 64); return v }
		s := ClassBaseStats[proto.Class_ClassShaman]
		s[stats.Strength], s[stats.Agility], s[stats.Stamina], s[stats.Intellect], s[stats.Spirit] = read("RS_STR"), read("RS_AGI"), read("RS_STA"), read("RS_INT"), read("RS_SPI")
		s[stats.Health], s[stats.AttackPower] = read("RS_HP"), read("RS_AP")
		ClassBaseStats[proto.Class_ClassShaman] = s
		x := ExtraClassBaseStats[proto.Class_ClassShaman]
		x[stats.Mana] = read("RS_MANA")
		ExtraClassBaseStats[proto.Class_ClassShaman] = x
		CritPerAgiMaxLevel[proto.Class_ClassShaman], CritPerIntMaxLevel[proto.Class_ClassShaman] = read("RS_CRITAGI"), read("RS_CRITINT")
	}
	for class, races""")],
 # Who is struck looks at his list after each of his own swings, as who is not.
 'sim/core/attack.go':[('	if !sim.Options.Interactive && (wa.unit.Rotation != nil) && !wa.unit.Metrics.isTanking {\n','	if !sim.Options.Interactive && (wa.unit.Rotation != nil) {\n')],
 # The totems of a group have the rank of level 60: these have his. The first two ranks of Windfury Totem add no attack power (EV-0002).
 'sim/core/buffs/buffs_auto_gen.go':[('var manaSpringTotemSpell = spelldata.MustFind(10494)','var manaSpringTotemSpell = spelldata.Ranked(5677, 10491, 10493, 10494).Highest()')],
 'sim/core/buffs/drivers.go':[('import (\n','import (\n\t"os"\n\t"strconv"\n'),('	attackPower := WindfuryTotemPriority()\n','''	attackPower := WindfuryTotemPriority()
	if gust, err := strconv.ParseFloat(os.Getenv("RS_GUST"), 64); err == nil {
		attackPower = gust
	}
''')],
 # Nine strikes a minute: the count is that of the last rank, the only one that the reference puts on a weapon. A fire of the second rank of
 # Flametongue Weapon deals two points less than its row says: real fights show it (ShamanStrikes.lua, LESS).
 'sim/shaman/weapon_imbues.go':[('float64(frostbrandWeaponAttack.RPPM)','9'),('SwingSpeed/100 + damage.Roll(sim)\n','''SwingSpeed/100 + damage.Roll(sim)
		if flametongueWeaponAttack.ID == 29470 {
			baseDamage -= 2
		}
''')]}
def copy(folder):
    for name in ('go.mod','go.sum','sim','assets','ui/specs/shaman'):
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
    (folder/'cmd/low').mkdir(parents=True,exist_ok=True);shutil.copy(here/'enhancement.go',folder/'cmd/low/main.go')
    subprocess.run(['go','build','-tags=with_db','-o','low','./cmd/low'],cwd=folder,check=True)

# ---- the list of the beta (ShamanStrikes.lua), in the words of the reference
def const(v):return {'const':{'val':v}}
def spell(i):return {'spellId':{'spellId':i}}
def compare(op,left,right):return {'cmp':{'op':op,'lhs':left,'rhs':const(right)}}
def cast(i,when=None):return {'action':{**({'condition':when} if when else {}),'castSpell':spell(i)}}
MAELSTROM=408505
def rotation(vm,c):
    """A line of which he has no rank is not there, nor one that asks for the aura of a talent that he does not have."""
    S,w,T=c.spells,c.ways,c.talents
    def know(word):return S[word].id if not S[word].none else None
    water=T.waterShield and w.water;shield=know('water') if water else w.shield and know('shield')
    air=w.air and know('wind' if w.air=='wind' else 'grace');ground=w.earth and know('strength');spring=w.spring and know('spring')
    fire=w.fire and (know('magma') if w.fire=='magma' or c.crowd and know('magma') else know('searing'))
    before=[(-5.5,shield),(-4,air),(-3,spring),(-2,ground),(-1,fire)];out=[]
    def stands(i,kind):
        if i:out.append(cast(i,compare('OpLe',{'totemRemainingTime':{'totemType':kind}},'2s')))
    # Below level 60 the blows that he receives empty his shield, and he raises it again after the fight.
    if water and not(c.lands and c.level<60):out.append(cast(know('water'),{'not':{'val':{'auraIsActive':{'auraId':spell(408510)['spellId'],'includeReactionTime':True}}}}))
    stands(air,'Air');stands(ground,'Earth');stands(spring,'Water');stands(fire,'Fire')
    flame=w.flame and [{'action':{'multidot':{**spell(know('flame')),'maxDots':3 if c.crowd else 1,'maxOverlap':const('0ms')}}}] or []
    strike=[cast(17364)] if T.stormstrike and w.storm else []
    bolt=[cast(know('bolt'),compare('OpEq',{'auraNumStacks':{'auraId':{'spellId':MAELSTROM},'includeReactionTime':True}},'5'))] if T.maelstromWeapon and w.bolt else []
    shock=[cast(know(w.shock))] if w.shock else [];nova=[cast(know('nova'))] if w.nova and w.fire else []
    out+=nova+flame+strike+shock+bolt if c.crowd else flame+strike+bolt+shock+nova
    return json.dumps({'type':'TypeAPL','prepullActions':[{**cast(i),'doAtValue':const('%gs'%at)} for at,i in before if i],'priorityList':out})

# ---- the fights: what is said here, then what each one draws
def fights():
    out=[]
    def add(kind,level,seed,hand='two',way='usual',above=0,seconds=20,front=True,**more):
        out.append(dict(kind=kind,level=level,seed=seed,hand=hand,way=way,foe=level+above,seconds=seconds,spread=5,front=front,**more))
    # The beta: alone in front of one creature of his level.
    for level in (10,12,15,18,20,23,26,28,30,32,34,36,38,40,42,44,46,48,50,52,54,56,58):
        add('alone',level,1);add('alone',level,2,'shield','thunder')
        if level%10==0:
            add('alone',level,3,'staff');add('alone',level,4,'one','thunder')
            add('long',level,5,seconds=40);add('long',level,6,'shield','thunder',seconds=40)
            add('any talents',level,7,way='any');add('any talents',level,8,'shield','any',seconds=40);add('any talents',level,9,way='any',above=1)
            for above in (1,2,3):add('above',level,9+above,above=above)
            # In a group: the creature looks at somebody else.
            add('behind',level,13,front=False);add('behind',level,14,'shield','thunder',front=False,above=2)
    for level in (30,40,50):add('three',level,15,count=3);add('three',level,16,'shield','thunder',count=3,options=dict(fire='magma',noNova=False,noFlame=False))
    # His other habits: what sits on his weapon, which totems stand, which shock.
    for level,imbue in ((10,'rockbiter'),(22,'rockbiter'),(38,'rockbiter'),(55,'rockbiter'),(24,'frostbrand'),(40,'frostbrand'),(58,'frostbrand'),(35,'flametongue'),(48,'flametongue'),(20,'none')):add('imbue',level,17,options=dict(imbue=imbue))
    for level,options in ((28,dict(fire='magma')),(47,dict(fire='magma',noNova=False)),(16,dict(noNova=False)),(24,dict(fire='none')),(36,dict(fire='searing')),(44,dict(air='grace')),(57,dict(air='none')),(25,dict(shock='frost')),(50,dict(shock='frost')),
        (33,dict(shock='none',noFlame=False)),(22,dict(noFlame=True)),(34,dict(noFlame=False)),(46,dict(noFlame=False)),(58,dict(noFlame=False,fire='searing')),(27,dict(noEarth=True,noSpring=True)),(45,dict(noStorm=True)),(43,dict(noBolt=True)),
        (12,dict(noShield=False)),(21,dict(noShield=False)),(38,dict(noShield=False)),(55,dict(noShield=False,noFlame=False,fire='searing',noNova=False))):add('habits',level,18,options=options)
    add('skill',40,1,lack=10);add('skill',40,2,'shield',above=3,lack=25);add('skill',20,3,lack=12)
    add('weaker',40,3,above=-3);add('weaker',20,4,above=-2,seconds=40)
    add('unlearned',34,2,unlearned=(6041,10412,8232,945,8512));add('unlearned',55,3,unlearned=(10448,10438,10437,10436,10435,16315,10414,10413,10614,15207))
    add('long cooldowns',50,2,seconds=40,options=dict(cooldowns=True),race='Troll');add('long cooldowns',55,3,seconds=40,options=dict(cooldowns=True),race='Tauren')
    # Level 60 in front of a creature, which strikes there too. The reference spends a global cooldown on what a Dwarf does for himself.
    add('level 60',60,1,seconds=40,race='Tauren');add('level 60',60,2,'shield','thunder',seconds=40,race='Troll');add('level 60',60,3,'staff',above=1,seconds=40,race='Tauren')
    add('level 60',60,4,way='usual',above=2,seconds=20,race='WindshaperSkyborne',options=dict(noNova=True,fire='searing'));add('level 60',60,5,count=3,seconds=40,race='Tauren')
    return out
def draw(vm,q):
    """The character of a fight, as tests/low_enhancement_refs.json keeps it."""
    race,talents,*gear=vm.globals().lowDraw.draw(q['level'],q.pop('seed'),q.pop('hand'),q.pop('way'),q.pop('race',None))
    return dict(dict(race=race,talents=talents,gear=sorted(list(gear[j:j+3]) for j in range(0,len(gear),3))),**q)

# ---- what the reference calls them
def named(vm):
    out={'other_id:OtherActionAttack tag:14':'Main Hand','439440':'Windfury Weapon','10610':'Windfury Totem','17364':'Stormstrike','10444':'Flametongue Weapon','29469':'Flametongue Weapon','29470':'Flametongue Weapon'}
    words=dict(bolt='Lightning Bolt',chain='Chain Lightning',earth='Earth Shock',frost='Frost Shock',flame='Flame Shock',nova='Fire Nova',magma='Magma Totem',searing='Searing Totem',shield='Lightning Shield',frostbrand='Frostbrand Weapon')
    for word,name in words.items():
        for q in vm.globals().DeltaSimStrikeRanks[word].values():
            for i in (q[1],q[len(q)]):
                if i>100:out[str(int(i))]=out['%d/1'%i]=name
            if word in('bolt','chain'):out['%d/6'%q[1]]=name+' overload'
    return out
COUNTS=('dps','casts','hits','crits','glances','blocks','misses','dodges','parries','ticks','crits of ticks')
IMBUES=dict(windfury='WindfuryWeapon',flametongue='FlametongueWeapon',frostbrand='FrostbrandWeapon',rockbiter='RockbiterWeapon')
def asked(vm,r,n,seed,trace=()):
    b,d=low.sheet(vm,r);g=vm.globals();p=g.DeltaSimProfiles.build(b,d)
    assert not p.error,(r,p.error)
    c=g.DeltaSimEngine.Prepare(p);c.crowd=(r.get('count') or 1)>1
    list_=json.loads(rotation(vm,c))
    if c.long:list_['priorityList'].insert(sum('totemRemainingTime' in json.dumps(q) for q in list_['priorityList']),{'action':{'autocastOtherCooldowns':{}}})
    return dict(Text=g.DeltaSim.exchange.fight(b,d),Rotation=json.dumps(list_),Imbue=IMBUES.get(c.ways.imbue,'NoImbue'),Front=r['front'],Blow=2*g.DeltaSimGrowth.blows(r['foe']) if r['front'] else 0,
        Lack=r.get('lack',0),Gust=str(c.spells.wind.gust),N=n,Seed=seed,Trace=list(trace))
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
def make(folder,n,only=None):
    folder.mkdir(parents=True,exist_ok=True)
    if not (folder/'low').exists():copy(folder)
    vm=machine();rows=[draw(vm,q) for q in fights()]
    if only:rows=[r for r in rows if r['level'] in only]
    play(vm,folder,rows,n);write(rows,folder/'part.json' if only else low.REFS)
def machine():
    vm=low.load();vm.execute((here/'enhancement.lua').read_text(encoding='utf8'),name='enhancement.lua');return vm
def write(rows,out):
    head=dict(source='wowsims/forever %s, a copy that accepts another level (tools/below60/enhancement.py)'%REVISION,by=COUNTS)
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
