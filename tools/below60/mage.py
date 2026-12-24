"""WoWSims Forever itself, asked for a Mage below level 60: the fights that tests/low_mage.py plays again.

The reference only knows level 60. A copy of it accepts another level with two changes of reference.py, the level and the last rank that
this level can learn, then the bare character (DeltaSim/Growth.lua) and the rank of Arcane Intellect. Both programs play one list, that of
the beta: what real Mages cast at one creature (DeltaSim/MageCombat.lua). A small gap says that both draw the same number from the same
rules. It says nothing of the game: the logs do (tools/below60/logs.py).

    python tools/below60/mage.py --make <empty folder>   tests/low_mage_refs.json again: Go, the protocol already generated in
                                                         .ref/forever (tools/setup_reference.sh). What was already played stays;
                                                         --all plays everything, a quarter of an hour on two cores
    python tools/below60/mage.py --make <folder> --trace 12 7 Casting   fight 7 of the stored case 12 in WoWSims, the lines with this word
    python tests/low_mage.py --detail                    the same fights here, technique by technique

DELTASIM_REFERENCE names another checkout of WoWSims. The characters are drawn by mage.lua, mage.go asks the reference."""
import argparse,json,os,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
os.chdir(root);sys.path[:0]=[str(root/'tests'),str(root/'tools'),str(here)]
import low_mage,reference
ref=Path(os.getenv('DELTASIM_REFERENCE') or root/'.ref/forever')
REVISION='55cd345487e2d4b3d993e616439817c986850e3b'
CHANGES={**{k:reference.CHANGES[k] for k in ('sim/core/constants.go','sim/core/spelldata/ladder.go')},
 'sim/core/base_stats.go':[('import (\n','import (\n\t"os"\n\t"strconv"\n\n'),('func init() {\n\tfor class, races',"""func init() {
	if CharacterLevel < 60 {
		read := func(name string) float64 { v, _ := strconv.ParseFloat(os.Getenv(name), 64); return v }
		s := ClassBaseStats[proto.Class_ClassMage]
		s[stats.Strength], s[stats.Agility], s[stats.Stamina], s[stats.Intellect], s[stats.Spirit] = read("RS_STR"), read("RS_AGI"), read("RS_STA"), read("RS_INT"), read("RS_SPI")
		s[stats.Health], s[stats.AttackPower] = read("RS_HP"), read("RS_AP")
		ClassBaseStats[proto.Class_ClassMage] = s
		x := ExtraClassBaseStats[proto.Class_ClassMage]
		x[stats.Mana] = read("RS_MANA")
		ExtraClassBaseStats[proto.Class_ClassMage] = x
		CritPerAgiMaxLevel[proto.Class_ClassMage], CritPerIntMaxLevel[proto.Class_ClassMage] = read("RS_CRITAGI"), read("RS_CRITINT")
	}
	for class, races""")],
 # A buff of the group has the rank of level 60: this one has his.
 'sim/core/buffs/buffs_auto_gen.go':[('var arcaneIntellectSpell = spelldata.MustFind(10157)','var arcaneIntellectSpell = spelldata.Ranked(1459, 1460, 1461, 10156, 10157).Highest()')]}
def copy(folder):
    for name in ('go.mod','go.sum','sim','assets','ui/specs/mage'):
        x=ref/name;(folder/name).parent.mkdir(parents=True,exist_ok=True)
        (shutil.copytree if x.is_dir() else shutil.copy)(x,folder/name)
    for name,pairs in CHANGES.items():
        text=(folder/name).read_text(encoding='utf8')
        for a,b in pairs:
            assert text.count(a)==1,(name,a);text=text.replace(a,b)
        (folder/name).write_text(text,encoding='utf8')
    (folder/'cmd/low').mkdir(parents=True);shutil.copy(here/'mage.go',folder/'cmd/low/main.go')
    subprocess.run(['go','build','-tags=with_db','-o','low','./cmd/low'],cwd=folder,check=True)

# ---- the list of the beta (MageCombat.lua), in the words of the reference
def const(v):return {'const':{'val':v}}
def spell(i,**more):return {'spellId':{'spellId':i,**more}}
def compare(op,left,right):return {'cmp':{'op':op,'lhs':left,'rhs':const(right) if isinstance(right,str) else right}}
def every(*l):return {'and':{'vals':list(l)}}
def either(*l):return {'or':{'vals':list(l)}}
def no(x):return {'not':{'val':x}}
def soon(i,rank):return compare('OpLe',{'spellTimeToReady':spell(i,rank=rank)},'200ms')
def aura(i,late=False):return {'auraId':{'spellId':i},**({'includeReactionTime':True} if late else {})}
def stacks(i,late=False,**who):return {'auraNumStacks':{**who,**aura(i,late)}}
CHARGE,BARRAGE,FINGERS,CHILL,HEAT,FRIGID=400573,400589,400669,12579,400625,1326891
GIVEN={'arcaneBlast','arcaneWrath','pyroblast','iceLance','iceBarrier'} # the spells that a talent teaches
def rotation(ids,style,armed,finishing,talents,options,ranks,level):
    """ids: the spell of each word at its last rank. A line that asks for the aura of a talent he does not have is left out: the reference
    would read it as a yes."""
    def know(word):return ids.get(word) if word not in GIVEN or word in talents else None
    out=[];bolt,ball=know('frostbolt') or know('fireball'),know('fireball') or know('frostbolt');quick=know('fireBlast') and not options.get('noFireBlast') and (style!='frost' or level<30)
    # The spell between two others, and the one that leaves first.
    rest,first=(know('arcaneMissiles') or bolt,know('arcaneWrath') or know('arcaneBlast') or bolt) if style=='arcane' else (know('scorch') if 'improvedScorch' in talents and know('scorch') else ball,ball) if style=='fire' else (bolt,bolt)
    # The wand is never queued behind a cast (core/spell_queueing.go): when it ends the creature, everything else has to stop.
    late=finishing>0 and compare('OpGt',{'remainingTime':{}},'%gs'%finishing)
    # It costs no turn: without a condition the reference would take it in hand behind every instant and in the middle of a channel. It would
    # also go on shooting through a long spell queued for the end of its cooldown.
    waits=[know(w) for w in (('arcaneWrath',) if style=='arcane' else ())+(('fireBlast',) if quick else ()) if know(w)]
    def wand():
        alone=[either(compare('OpGt',{'spellTimeToReady':spell(i)},'400ms'),compare('OpLt',{'currentMana':{}},{'spellCurrentCost':spell(i)})) for i in waits]
        if alone and late:alone=[either(no(late),every(*alone))]
        return {'action':{'condition':every({'gcdIsReady':{}},*alone),'channelSpell':{**spell(5019),'interruptIf':const('true')}}}
    def cast(i,when=None):
        when=every(late,when) if late and when else late or when
        return {'action':{**({'condition':when} if when else {}),'castSpell':spell(i)}}
    if know('arcaneMissiles') and 'missileBarrage' in talents:out.append(cast(know('arcaneMissiles'),{'auraIsActive':aura(BARRAGE,True)}))
    blast=[cast(know('fireBlast'),soon(know('fireBlast'),ranks['fireBlast']))] if quick else []
    if style=='frost':
        if know('coneOfCold') and 'wintersChill' in talents and not options.get('noCone'):out.append(cast(know('coneOfCold'),compare('OpEq',stacks(CHILL,True,sourceUnit={'type':'CurrentTarget'}),'5')))
        if know('iceLance') and 'fingersOfFrost' in talents and not options.get('noLance'):out.append(cast(know('iceLance'),every(compare('OpEq',stacks(FINGERS),'1'),{'spellIsCasting':spell(know('frostbolt') or 116)})))
        if know('iceBarrier') and not options.get('noBarrier'):out.append(cast(know('iceBarrier'),compare('OpLe',{'auraRemainingTime':aura(FRIGID)},'3')))
        out+=blast
    elif style=='fire':
        if know('pyroblast') and 'heatingUp' in talents:out.append(cast(know('pyroblast'),every(compare('OpEq',stacks(HEAT),'3'),no({'spellIsCasting':spell(know('pyroblast'))}))))
        out+=blast
    else:
        if know('arcaneBlast'):
            n=options.get('charges',2);same={'spellIsCasting':spell(know('arcaneBlast'))}
            out.append(cast(know('arcaneBlast'),either(compare('OpLt',stacks(CHARGE),str(n-1)),every(compare('OpLt',stacks(CHARGE),str(n)),no(same)),every({'auraIsActive':aura(CHARGE)},compare('OpLt',{'auraRemainingTime':aura(CHARGE)},{'spellCastTime':spell(know('arcaneBlast'))})))))
        if know('arcaneWrath'):out.append(cast(know('arcaneWrath')))
        out+=blast
    if rest:out.append(cast(rest))
    if armed:out.append(wand())
    before=[{'action':{'castSpell':spell(first)},'doAtValue':{'math':{'op':'OpMul','lhs':{'spellCastTime':spell(first)},'rhs':const('-1')}}}] if first else []
    return json.dumps({'type':'TypeAPL','prepullActions':before,'priorityList':out})

# ---- the fights: what is said here, then what each one draws
def fights():
    out=[]
    def add(kind,level,seed,tree,way=None,above=0,seconds=20,options={},**more):
        out.append(dict(kind=kind,level=level,seed=seed,tree=tree,way=way,foe=level+above,seconds=seconds,spread=5,options=options,**more))
    # The beta: one creature of his level, about twenty seconds, the three trees with the talents of real Mages.
    for level in (10,20,30,40,50):
        for tree in ('frost','arcane','fire'):
            for seed in (1,2):add('alone',level,seed,tree)
            add('long',level,3,tree,seconds=40,above=1+(level//10)%3)
    for level in (12,15,18,23,26,34,36,38,44,47,54,58):
        for j,tree in enumerate(('frost','arcane','fire')):add('alone',level,4+j,tree,above=(level+j)%4-1 if level%2 else 0)
    # The road that the addon advises.
    for level in (16,24,33,42,52):
        for tree in ('frost','arcane','fire'):add('road',level,7,tree,'road')
    # The wand has another share than the one of the beta: none, or most of the fight. Then it does all the work once the mana is gone.
    for level in (10,20,30,40,50):
        add('spells',level,11,('frost','arcane','fire')[level//10%3],options=dict(finishing=0));add('finishing',level,11,('arcane','fire','frost')[level//10%3],options=dict(finishing=12))
    for level,tree in ((14,'frost'),(26,'arcane'),(35,'frost'),(45,'fire'),(55,'arcane')):add('dry',level,12,tree,seconds=90,bare=True)
    add('skill',20,13,'frost',lack=9);add('skill',40,13,'frost',options=dict(finishing=8),lack=30,above=3)
    # Other habits, creatures of other levels, ranks that he has not bought.
    for level in (30,45):add('charges',level,14,'arcane',options=dict(charges=4));add('charges',level,14,'arcane',options=dict(charges=1))
    for level in (36,48,56):add('plain',level,15,'frost',options=dict(noLance=True,noCone=True,noBarrier=True));add('plain',level,16,'fire',options=dict(noFireBlast=True))
    for above in (-5,-3,-1,1,2,3):add('creature',35,17+above,'frost',above=above);add('creature',25,27+above,'fire',above=above,seconds=40)
    add('ranks',34,40,'frost',missing=[8407,1240044]);add('ranks',50,41,'arcane',missing=[1239699,1326081,10211,10149,10197,6117,22782]);add('ranks',40,42,'fire',missing=[8402,12523,8413,8412])
    # One player in three has his talents five levels early, and the first rank of the spells that they teach.
    for level,tree in ((17,'fire'),(16,'arcane'),(17,'frost'),(22,'arcane'),(36,'frost'),(38,'frost')):add('ahead',level,44,tree,ahead=5)
    return out
def draw(vm,q):
    """The character of a fight, as tests/low_mage_refs.json keeps it."""
    race,talents,*gear=vm.globals().lowDraw.draw(q['level'],q['seed'],q['tree'],q['way'],q.pop('bare',None),q.pop('ahead',None))
    q.pop('seed');q.pop('way')
    return dict(dict(race=race,talents=talents,gear=sorted(list(gear[j:j+3]) for j in range(0,len(gear),3))),**q)

# ---- what the reference calls them
NAMES={}
def names(vm):
    for word,name in dict(frostbolt='Frostbolt',fireball='Fireball',fireBlast='Fire Blast',scorch='Scorch',pyroblast='Pyroblast',frostfireBolt='Frostfire Bolt',arcaneBlast='Arcane Blast',arcaneWrath='Arcane Wrath',iceLance='Ice Lance',
            coneOfCold='Cone of Cold',iceBarrier='Ice Barrier').items():
        for q in vm.globals().DeltaSimCasterRanks[word].values():NAMES[str(q[1])]=NAMES[str(q[1])+'/1']=name
    for i in (7268,7269,7270,8419,8418,10273,10274):NAMES[str(i)]='Arcane Missiles'
    NAMES.update({'412538':'Ignite','5019/1':'Shoot','1260198':'Touch of the Grave'})
def asked(vm,r,n,seed):
    low=vm.globals().low;b,d=low_mage.sheet(vm,r)
    ids,style,finishing,armed,talents=low.ranks(b,d);ids={k:int(v) for k,v in (q.split(':') for q in ids.split())}
    ranks={w:1+[q[1] for q in l.values()].index(ids[w]) for w,l in vm.globals().DeltaSimCasterRanks.items() if w in ids}
    return dict(Text=vm.globals().DeltaSim.exchange.fight(b,d),Rotation=rotation(ids,style,armed,finishing,[t.split(':')[0] for t in talents.split()],r['options'],ranks,r['level']),Armor='MageArmorMageArmor' if 'mageArmor' in ids else 'MageArmorFrostArmor',Lack=r.get('lack',0),N=n,Seed=seed)
def world(vm,r):
    G=vm.globals().DeltaSimGrowth;level=r['level'];t=G.bare('Human',level)
    return dict(os.environ,RS_LEVEL=str(level),RS_STR=str(t.str),RS_AGI=str(t.agi),RS_STA=str(t.sta),RS_INT=str(t.int),RS_SPI=str(t.spi),RS_HP=str(t.hp),RS_MANA=str(t.mana),RS_AP=str(t.ap),
        RS_CRITAGI=repr(G.agility(level)),RS_CRITINT=repr(G.intellect(max(10,level))),RS_UNLEARNED=','.join(map(str,r.get('missing',()))))
STATS=(3,13,2,30,5,6,7,8) # Intellect, Spirit, Stamina, mana, spell damage, arcane, fire, frost
def play(vm,folder,rows,n):
    """All the fights in the reference, a level and its missing ranks at a time: they are in the environment."""
    names(vm);worlds={};jobs=[]
    for j,r in enumerate(rows):
        if 'dps' not in r:worlds.setdefault((r['level'],tuple(r.get('missing',()))),[]).append((j,r))
    for (level,_),own in worlds.items():
        for part in range(0,len(own),5):jobs.append((own[part:part+5],world(vm,own[0][1]),[asked(vm,r,n*20//r['seconds'],1000+37*j) for j,r in own[part:part+5]]))
    def one(job):
        own,env,asks=job;name='%d_%d'%(own[0][0],len(own))
        (folder/(name+'.json')).write_text(json.dumps(asks))
        subprocess.run([str(folder/'low'),name+'.json',name+'.out'],cwd=folder,env=env,check=True)
        got=json.loads((folder/(name+'.out')).read_text())
        for (j,r),x,q in zip(own,got,asks):
            assert not x.get('error'),(r,x['error'][:600])
            by={}
            for key,v in x['by'].items():
                who=NAMES.get(key)
                if not who:
                    if v[1]>0:who='other '+key
                    else:continue
                w=by.setdefault(who,[0.]*5)
                # A tick is damage, never a cast of its own. The missiles are cast one by one here as in the addon.
                for k,a in enumerate((v[1],0 if key.endswith('/1') and who!='Shoot' else v[0],v[2],v[3],v[6])):w[k]+=a
            s,p=x['stats'],x['pseudo']
            r.update(n=q['N'],dps=round(x['dps'],3),sd=round(x['sd'],2),by={k:[round(a,4) for a in v] for k,v in sorted(by.items(),key=lambda q:-q[1][0])},stats=[round(s[i],4) for i in STATS]+[round(p[13],4),round(p[15],4),round(p[19]*(1+s[19]/1000),5),round(s[31],3),round(s[29],2),s[12]])
        print('level %d: %d fights'%(own[0][1]['level'],len(own)),flush=True)
    with ThreadPoolExecutor(2) as pool:list(pool.map(one,sorted(jobs,key=lambda q:-len(q[0]))))
def machine():
    vm=low_mage.load();vm.execute((here/'mage.lua').read_text(encoding='utf8'),name='mage.lua');return vm
def make(folder,n,every_=False):
    folder.mkdir(parents=True,exist_ok=True)
    if not (folder/'low').exists():copy(folder)
    vm=machine();rows=[draw(vm,q) for q in fights()]
    # A fight already played stays, unless --all asks for each of them again. Its place in the list gave it its luck.
    old=json.loads(low_mage.REFS.read_text(encoding='utf8')) if low_mage.REFS.exists() and not every_ else dict(rows=[])
    if old.get('fights')==n and REVISION in old['source']:
        for r,q in zip(rows,old['rows']):
            if {k:v for k,v in q.items() if k not in ('dps','sd','by','n','stats')}==r:r.update(q)
    play(vm,folder,rows,n)
    head=dict(source='wowsims/forever %s, a copy that accepts another level (tools/below60/mage.py)'%REVISION,fights=n)
    text=json.dumps(head)[:-1]+',"rows":[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in rows)+'\n]}\n'
    low_mage.REFS.write_text(text,encoding='utf8',newline='\n');print(low_mage.REFS,len(rows),'fights')
def trace(folder,i,seed,*words):
    vm=machine();r=json.loads(low_mage.REFS.read_text(encoding='utf8'))['rows'][int(i)];q=asked(vm,r,1,int(seed));q['Trace']=list(words)
    (folder/'trace.json').write_text(json.dumps([q]))
    subprocess.run([str(folder/'low'),'trace.json','/dev/null'],cwd=folder,env=world(vm,r),check=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--make',type=Path);ap.add_argument('--fights',type=int,default=60000);ap.add_argument('--all',action='store_true');ap.add_argument('--trace',nargs='+')
    a=ap.parse_args()
    if a.make and a.trace:trace(a.make.resolve(),*a.trace)
    elif a.make:make(a.make.resolve(),a.fights,a.all)
    else:low_mage.gaps(low_mage.load(),1200,True)
