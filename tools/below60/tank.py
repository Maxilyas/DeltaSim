"""WoWSims Forever itself, asked for a tank below level 60 who stands there and is struck: what tests/low_tank.py compares with
F.outlasts (Foe.lua), the average of a blow and the life it is taken from.

The reference only knows level 60. A copy of it accepts another level with two changes of reference.py, the level and the last rank
that this level can learn, then the bare character (DeltaSim/Growth.lua) and the form of a Druid who is no dire bear yet. This says
that both programs draw the same number from the same rules, not that the game does: 110 dungeons do (docs/AVANT-60.md).

    python tools/below60/tank.py --make <empty folder>      tests/low_tank_refs.json again: Go, the protocol already generated in
                                                            .ref/forever (tools/setup_reference.sh), a few minutes on two cores

    python tools/below60/tank.py --make <folder> --fights   tests/low_tank_dps_refs.json: what he deals, by the list of his page with the ranks of
                                                            his level, ten minutes more. --only 20 35 plays these levels, into the folder
    python tools/below60/tank.py --make <folder> --trace 12 7 Gained   fight 7 of the stored case 12, the lines with this word

DELTASIM_REFERENCE names another checkout of WoWSims. The characters are drawn by tests/low_tank.py and below, tank.go and tank_fights.go ask
the reference."""
import argparse,importlib.util,json,os,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
os.chdir(root);sys.path[:0]=[str(root/'tests'),str(root/'tools'),str(here)]
import low_tank,low_tank_dps,reference
# tests/ has a warrior.py too.
spec=importlib.util.spec_from_file_location('warrior60',here/'warrior.py');warrior=importlib.util.module_from_spec(spec);spec.loader.exec_module(warrior)
ref=Path(os.getenv('DELTASIM_REFERENCE') or root/'.ref/forever')
CHANGES={**{k:reference.CHANGES[k] for k in ('sim/core/constants.go','sim/core/spelldata/ladder.go')},
 'sim/core/base_stats.go':[('import (\n','import (\n\t"os"\n\t"strconv"\n\n'),('func init() {\n\tfor class, races',"""func init() {
	if CharacterLevel < 60 {
		read := func(name string) float64 { v, _ := strconv.ParseFloat(os.Getenv(name), 64); return v }
		class := proto.Class(proto.Class_value["Class"+os.Getenv("RS_CLASS")])
		s := ClassBaseStats[class]
		s[stats.Strength], s[stats.Agility], s[stats.Stamina], s[stats.Health] = read("RS_STR"), read("RS_AGI"), read("RS_STA"), read("RS_HP")
		s[stats.AttackPower] = read("RS_AP")
		CritPerAgiMaxLevel[class] = read("RS_CRITAGI")
		if class != proto.Class_ClassWarrior {
			s[stats.Intellect], s[stats.Spirit] = read("RS_INT"), read("RS_SPI")
			x := ExtraClassBaseStats[class]
			x[stats.Mana] = read("RS_MANA")
			ExtraClassBaseStats[class] = x
			CritPerIntMaxLevel[class] = read("RS_CRITINT")
		}
		ClassBaseStats[class] = s
	}
	for class, races""")],
 'sim/druid/feralbear/feralbear.go':[('druid.New(character, druid.DireBear,','druid.New(character, core.Ternary(core.CharacterLevel < 40, druid.Bear, druid.DireBear),'),
  ('	bear.DireBearFormAura.Activate(sim)\n','	core.Ternary(core.CharacterLevel < 40, bear.BearFormAura, bear.DireBearFormAura).Activate(sim)\n')],
 # Two passives that the trainer teaches, at levels 20 and 32.
 'sim/druid/druid.go':[('	druid.registerPoised()\n','	if core.CharacterLevel >= 32 {\n		druid.registerPoised()\n	}\n')],
 'sim/druid/omen_of_clarity.go':[('		return sim.Proc(druid.ModifiedProcChance(omen.ClassFlags, chance), trigger.Name)\n','		return core.CharacterLevel >= 20 && sim.Proc(druid.ModifiedProcChance(omen.ClassFlags, chance), trigger.Name)\n')],
 # What weakens a target has the rank of level 60: these have his.
 'sim/core/buffs/debuffs_auto_gen.go':[('var faerieFireSpell = spelldata.MustFind(9907)','var faerieFireSpell = spelldata.Ranked(770, 778, 9749, 9907).Highest()'),
  ('var sunderArmorSpell = spelldata.MustFind(11597)','var sunderArmorSpell = spelldata.Ranked(7386, 7405, 8380, 11596, 11597).Highest()'),
  ('var thunderClapSpell = spelldata.MustFind(11581)','var thunderClapSpell = spelldata.Ranked(6343, 8198, 8204, 8205, 11580, 11581).Highest()')],
 # A technique of which he has no rank is not there at all, and Bloodrage is ready as often as a minute brings it back (warrior.py).
 **{k:v for k,v in warrior.CHANGES.items() if k.startswith('sim/warrior/')}}
CHANGES['sim/warrior/warrior.go']=[q for q in CHANGES['sim/warrior/warrior.go'] if 'BerserkerRage' not in q[0] and 'Recklessness' not in q[0]]+warrior.learnt('ShieldBlock Revenge')
def copy(folder):
    for name in ('go.mod','go.sum','sim','assets','ui/specs/druid','ui/specs/paladin','ui/specs/warrior'):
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
    for name,out in (('tank.go','low'),('tank_fights.go','fights')):
        (folder/'cmd'/out).mkdir(parents=True,exist_ok=True);shutil.copy(here/name,folder/'cmd'/out/'main.go')
        subprocess.run(['go','build','-tags=with_db','-o',out,'./cmd/'+out],cwd=folder,check=True)

SLOTS={1:0,2:1,3:2,15:3,5:4,9:5,10:6,6:7,7:8,8:9,11:10,12:11,13:12,14:13,16:14,17:15,18:16}
def asked(r,seed):
    return dict(Class=r['class'],Race={'Scourge':'Undead'}.get(r['race'],r['race']),Talents=r['talents'],Gear=[[SLOTS[a],b] for a,b in r['gear']],Foe=r['foe'],Blow=r['blow'],
        Fury=25780 if r['class']=='PALADIN' and r['level']>=16 else 0,N=2000,Seed=seed)
def world(key,t):return dict(os.environ,RS_LEVEL=str(key[1]),RS_CLASS=key[0].capitalize(),**{'RS_'+k.upper():repr(v) for k,v in t.items()})
def make(folder):
    if not (folder/'low').exists():copy(folder)
    else:build(folder)
    rows=low_tank.drawn()
    def one(key):
        own=[(j,r) for j,r in enumerate(rows) if (r['class'],r['level'])==key];name='%s%d'%key;t=own[0][1]['bare']
        env=world(key,t)
        (folder/(name+'.json')).write_text(json.dumps([asked(r,1000+37*j) for j,r in own]))
        subprocess.run([str(folder/'low'),name+'.json',name+'.out'],cwd=folder,env=env,check=True)
        for (j,r),x in zip(own,json.loads((folder/(name+'.out')).read_text())):
            assert not x.get('error'),(r,x['error'][:600])
            r.pop('bare');r.update(taken=round(x['taken'],3),blows=[round(v,2) for v in x['blows']],life=round(x['life'],1),armor=round(x['armor'],1),agility=x['agility'],strength=x['strength'],stamina=x['stamina'])
    with ThreadPoolExecutor(2) as pool:list(pool.map(one,sorted({(r['class'],r['level']) for r in rows})))
    low_tank.STORED.write_text('[\n'+',\n'.join(json.dumps(r) for r in rows)+'\n]\n',encoding='utf8')
    print(low_tank.STORED.name,len(rows))

# ---- what he deals: what is said here, then what each fight draws
def fights():
    out=[]
    for token in ('WARRIOR','PALADIN','DRUID'):
        def add(kind,level,luck,above=0,seconds=20,**more):out.append(dict({'class':token},kind=kind,level=level,luck=luck,foe=level+above,seconds=seconds,**more))
        for level in (10,12,16,20,25,30,35,40,45,50,55,58):
            for luck in (1,2):add('alone',level,luck)
            if level>=20:add('any talents',level,3,any=level+7);add('any talents',level,4,any=level+13,seconds=40)
        for level in (20,35,50):
            for above in (-3,1,3):add('above' if above>0 else 'weaker',level,5+above,above=above)
            add('long',level,9,seconds=40);add('three',level,10,count=3);add('two',level,11,count=2)
            if token=='WARRIOR':add('sunder',level,12,options=dict(sunder='keep'));add('no Rend',level,13,options=dict(rend=False));add('no shield',level,14,bare=True)
            elif token=='PALADIN':
                add('ground',level,12,options=dict(noConsecration=False));add('righteous',level,13,options=dict(seal='righteous'));add('undead',level,14,mob=8);add('no shield',level,15,bare=True)
            else:add('no fire',level,12,options=dict(noFaerie=True));add('no bleed',level,13,options=dict(noLacerate=True));add('fire',level,14,options=dict(noFaerie=False))
    return out
RACES={'WARRIOR':('Human','Tauren','NightElf','Orc','Dwarf'),'PALADIN':('Human','Dwarf'),'DRUID':('NightElf','Tauren')}
def draw(q):
    """The character of a fight: what tests/low_tank.py puts on, his way to 60 as far as his level takes him, or any legal talents."""
    import advice
    assert advice.SETUP.count(low_tank.FITS)==1 or low_tank.SHIELD in advice.SETUP
    if low_tank.SHIELD not in advice.SETUP:advice.SETUP=advice.SETUP.replace(low_tank.FITS,'not i.effects and '+low_tank.SHIELD+low_tank.FITS)
    token,level,luck=q['class'],q['level'],q.pop('luck')
    vm=advice.session(token,low_tank_dps.ROLE[token],level,'Horde' if luck%2 else 'Alliance','',luck,'en')
    talents,gear=list(vm.execute(low_tank.DRAW.replace('talents.redoubt=nil','--')))[:2]
    bare=dict(vm.eval('{(function() local G=DeltaSimGrowth;local t=G.bare("Human",S.live.level);return {str=t.str,agi=t.agi,sta=t.sta,int=t.int or 0,spi=t.spi or 0,hp=t.hp,ap=t.ap or 0,mana=t.mana or 0,critagi=G.agility(S.live.level),critint=G.intellect and S.class.key~="WARRIOR" and G.intellect(S.live.level) or 0} end)()}')[1].items())
    gear=sorted([int(x) for x in g.split(',')]+[0] for g in gear.split())
    if q.pop('bare',None):gear=[g for g in gear if g[0]!=17]
    if q.get('any'):talents=low_tank_dps.lua(token,level).globals().low.any(level,q.pop('any'))
    return dict(q,race=RACES[token][luck%len(RACES[token])],talents=talents,gear=gear),bare
LAST={'WARRIOR':dict(heroic=11567,cleave=20569,rend=11574,sunder=11597,shout=11551,bash=23925,revenge=11601,clap=11581,guard=2565,bloodrage=2687),
 'PALADIN':dict(fury=20423,righteous=20293,strike=10333,ground=20924,exorcism=10314,shock=20930,shield=1239570,aura=10301),
 'DRUID':dict(maul=9881,gore=1238070,swipe=9908,lacerate=1235827,faerie=9907)}
PAGES={'WARRIOR':'ui/specs/warrior/protection/apls:default','PALADIN':'ui/specs/paladin/protection/apls:default','DRUID':'ui/specs/druid/feralbear/apls:adaptive'}
def said(id):return '"castSpell":{"spellId":{"spellId":%d'%id
# The powers of a people come back in minutes: they are for a boss (WarriorCombat.lua, long).
PEOPLE=[20572,20554,1259813,1259799]
def played(vm,r,n,seed,trace=()):
    """The same fight in the words of tank_fights.go. A rank that he lacks is a spell that nobody has."""
    g=vm.globals();token,options=r['class'],r.get('options',{});b,d=low_tank_dps.sheet(vm,r);p=g.DeltaSimProfiles.build(b,d);assert not p.error,p.error
    known=g.DeltaSimClasses.active.combat.known(p);ids={str(last):int(known[w][1] if token!='PALADIN' else known[w].spell) if known[w] else 1 for w,last in LAST[token].items()}
    hidden,never,before,rage,sure=[],[],[],0,[]
    if token=='WARRIOR':
        # Alone he only sunders when he says so, and a Thunder Clap is for several (WarriorTank.lua).
        ids.update({'11556':1,'20230':1,'12328':1,'20662':1});never=[871,12975,12328,20594,1299026]
        hidden=['"auraId":{"spellId":27648']+([] if options.get('sunder') else [said(ids['11597'])])+([said(ids['11574'])] if options.get('rend') is False else [])
        r['shout']=round(g.DeltaSimEngine.Prepare(p).shout,4)
        # Without Shield Slam the reference drops the question of its cooldown, and never presses Rend again: here nothing delays it.
        if ids['23925']==1 or not p.talents.shieldSlam:sure=['DelayCheck']
        rage=10*(1-.05*(p.talents.boomingVoice or 0));before=[[str(ids['11551']),'-3s']]
    elif token=='PALADIN':
        never=[20594,1311015,20216]
        if options.get('noConsecration') is not False:ids['20924']=1
        # His seal, his aura and Righteous Fury before the creature comes: the page puts Righteousness aside, and names its seal by its aura.
        own=ids['20293'] if options.get('seal')=='righteous' or ids['20423']==1 else ids['20423']
        ids['20423']=own;before=[['25780','-90s'],[str(ids['10301']),'-88s'],[str(own),'-1.5s']]
    else:
        never=[22812,22842,29166];hidden=[said(9898),said(16979)]
        if options.get('noFaerie') or options.get('noFaerie') is None and r['level']<30:ids['9907']=1
        if options.get('noLacerate'):ids['1235827']=1
    gear=[[SLOTS[a],i,s] for a,i,s in r['gear']];G=g.DeltaSimGrowth
    return dict(Class=token,Race=r['race'],Talents=r['talents'],Gear=gear,List=PAGES[token],Ids=ids,Hidden=hidden,Never=never+PEOPLE,Always=sure,Before=before,Rage=rage,Bloodrage=repr(min(1,r['seconds']/60)),Foe=r['foe'],Mob=r.get('mob',0),
        Count=r.get('count',1),Armor=G.creature(r['foe']),Blow=2*G.blows(r['foe']),Seconds=r['seconds'],Spread=5,N=n*20//r['seconds'],Seed=seed,Trace=list(trace))
def deal(folder,n,only=None,classes=None):
    folder.mkdir(parents=True,exist_ok=True)
    if not (folder/'fights').exists():copy(folder)
    rows=[draw(q) for q in fights() if (not only or q['level'] in only) and (not classes or q['class'] in classes)];groups={}
    for j,(r,bare) in enumerate(rows):groups.setdefault((r['class'],r['level']),[]).append((j,r,bare))
    asks={key:(low_tank_dps.lua(*key),own) for key,own in groups.items()}
    asks={key:(low_tank_dps.named(vm,key[0]),own,[played(vm,r,n,1000+37*j) for j,r,_ in own]) for key,(vm,own) in asks.items()}
    def one(key):
        names,own,text=asks[key];name='fights%s%d'%key
        (folder/(name+'.json')).write_text(json.dumps(text))
        subprocess.run([str(folder/'fights'),name+'.json',name+'.out'],cwd=folder,env=world(key,own[0][2]),check=True)
        for (j,r,_),x,a in zip(own,json.loads((folder/(name+'.out')).read_text()),text):
            assert not x.get('error'),(r,x['error'][:900])
            by={}
            for k,v in x['by'].items():
                w=by.setdefault(names.get(k,k),[0]*len(v))
                for i,q in enumerate(v):w[i]+=q
            r.update(n=a['N'],dps=round(x['dps'],3),sd=round(x['sd'],2),stats=[round(v,4) for v in x['stats']],by={k:[round(q,3) for q in v] for k,v in sorted(by.items(),key=lambda q:-q[1][0]) if v[0]>0 or v[1]>0})
        print('%s %d: %d fights of %d each'%(*key,len(own),text[0]['N']),flush=True)
    with ThreadPoolExecutor(2) as pool:list(pool.map(one,sorted(groups)))
    out=low_tank_dps.REFS if not only and not classes else folder/'part.json'
    out.write_text('[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r,_ in rows)+'\n]\n',encoding='utf8');print(out,len(rows))
def trace(folder,file,i,seed,*words):
    r=json.loads(Path(file).read_text())[int(i)];vm=low_tank_dps.lua(r['class'],r['level']);bare=draw(dict(r,luck=1))[1]
    (folder/'trace.json').write_text(json.dumps([played(vm,r,1,int(seed),words)]))
    subprocess.run([str(folder/'fights'),'trace.json'],cwd=folder,env=world((r['class'],r['level']),bare),check=True)
if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument('--make',type=Path,required=True);args.add_argument('--fights',nargs='?',type=int,const=30000);args.add_argument('--only',type=int,nargs='+');args.add_argument('--class',dest='classes',nargs='+')
    args.add_argument('--trace',nargs='+');args.add_argument('--build',action='store_true')
    a=args.parse_args();folder=a.make.resolve()
    if a.build and (folder/'go.mod').exists():build(folder)
    if a.trace:trace(folder,low_tank_dps.REFS if not (folder/'part.json').exists() or a.trace[0]!='part' else folder/'part.json',*a.trace[a.trace[0]=='part':])
    elif a.fights:deal(folder,a.fights,a.only,a.classes)
    else:make(folder)
