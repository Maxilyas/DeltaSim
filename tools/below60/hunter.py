"""WoWSims Forever itself, asked for a Hunter of any level: the fights that tests/low_hunter.py plays again.

The reference only knows level 60. A copy of it accepts another level with the three changes of reference.py: the level, the last rank
that this level can learn, the bare character (DeltaSim/Growth.lua). The lists of priorities are its own, with the ranks of the level.
Where real fights below level 60 say something else than WoWSims, the copy follows them, like the engine: no 9 points more on an
aimed shot or on Multi-Shot, a creature that never blocks a shot and stops one point of any other blow, a hawk that reads the weapon as
the sheet of the game counts it. It looks at the pet that holds it, and the pet pays for Growl.
This says that both programs draw the same number from the same rules, not that the game does.

    python tools/below60/hunter.py --make <empty folder>   tests/low_hunter_refs.json again: Go, the protocol already generated in
                                                            .ref/forever (tools/setup_reference.sh). What was already played
                                                            stays; --all plays everything, a quarter of an hour on two cores
    python tests/low_hunter.py --detail                    the same fights here, technique by technique

DELTASIM_REFERENCE names another checkout of WoWSims. The characters are drawn by hunter.lua, hunter.go asks the reference."""
import argparse,json,os,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
os.chdir(root);sys.path[:0]=[str(root/'tests'),str(root/'tools'),str(here)]
import low_hunter,reference
ref=Path(os.getenv('DELTASIM_REFERENCE') or root/'.ref/forever')
REVISION='55cd345487e2d4b3d993e616439817c986850e3b'
BELOW='''package hunter

// What tools/below60/hunter.go says of each fight.
var Held, Growls bool
var AmmoDPS, QuiverHaste float64
'''
CHANGES={**{k:reference.CHANGES[k] for k in ('sim/core/constants.go','sim/core/spelldata/ladder.go')},
 'sim/core/base_stats.go':[('import (\n','import (\n\t"os"\n\t"strconv"\n\n'),('func init() {\n\tfor class, races',"""func init() {
	if CharacterLevel < 60 {
		read := func(name string) float64 { v, _ := strconv.ParseFloat(os.Getenv(name), 64); return v }
		s := ClassBaseStats[proto.Class_ClassHunter]
		s[stats.Strength], s[stats.Agility], s[stats.Stamina], s[stats.Intellect], s[stats.Spirit] = read("RS_STR"), read("RS_AGI"), read("RS_STA"), read("RS_INT"), read("RS_SPI")
		s[stats.Health], s[stats.AttackPower], s[stats.RangedAttackPower] = read("RS_HP"), read("RS_AP"), read("RS_RAP")
		ClassBaseStats[proto.Class_ClassHunter] = s
		x := ExtraClassBaseStats[proto.Class_ClassHunter]
		x[stats.Mana] = read("RS_MANA")
		ExtraClassBaseStats[proto.Class_ClassHunter] = x
		CritPerAgiMaxLevel[proto.Class_ClassHunter], CritPerIntMaxLevel[proto.Class_ClassHunter] = read("RS_CRITAGI"), read("RS_CRITINT")
	}
	for class, races""")],
 # The mark, the aura and the cloud of his level.
 'sim/core/buffs/debuffs_auto_gen.go':[('spelldata.MustFind(14325)','spelldata.Ranked(1130, 14323, 14324, 14325).Highest()'),
  ('spelldata.MustFind(1265904)','spelldata.Ranked(1265899, 1265901, 1265902, 1265903, 1265904).Highest()')],
 'sim/core/buffs/buffs_auto_gen.go':[('spelldata.MustFind(20906)','spelldata.Ranked(1299346, 1299348, 19506, 20905, 20906).Highest()')],
 # Nothing blocks a shot.
 'sim/core/spell_outcome.go':[('countHits bool) bool {\n	*chance += result.Target.GetTotalBlockChanceAsDefender','countHits bool) bool {\n	if spell.ProcMask.Matches(ProcMaskRanged) {\n		return false\n	}\n	*chance += result.Target.GetTotalBlockChanceAsDefender')],
 'sim/hunter/hunter.go':[('const normalizedShotBonus = 9\n','var normalizedShotBonus = core.TernaryFloat64(core.CharacterLevel < 60, 0, 9)\n'),
  ('	hunter.PseudoStats.BonusRangedDps += ammo.DPS\n','	if core.CharacterLevel < 60 {\n		ammo.DPS = AmmoDPS\n	}\n	hunter.PseudoStats.BonusRangedDps += ammo.DPS\n'),
  ('core.SymmetricMultiplierFromPercent(quivers[hunterOptions.QuiverBonus.String()].Haste)','core.SymmetricMultiplierFromPercent(core.TernaryFloat64(core.CharacterLevel < 60, QuiverHaste, quivers[hunterOptions.QuiverBonus.String()].Haste))')],
 'sim/hunter/rapid_fire.go':[('func (hunter *Hunter) registerRapidFire() {\n','func (hunter *Hunter) registerRapidFire() {\n	if !spellData.RapidFire.Learned() {\n		return\n	}\n')],
 'sim/hunter/summon_hawk.go':[('import (\n','import (\n	"math"\n'),
  ('	return hawkOwnerAPPerMainHandDPS * mainHand.DPS()\n','	if core.CharacterLevel < 60 {\n		return math.Floor(14 * (mainHand.BaseDamageMin + mainHand.BaseDamageMax) / 2 / mainHand.NormalizedSwingSpeed)\n	}\n	return hawkOwnerAPPerMainHandDPS * mainHand.DPS()\n'),
  ('		hunter.AddPet(hawk)\n','		hawk.PseudoStats.InFrontOfTarget = false\n		hunter.AddPet(hawk)\n')],
 'sim/hunter/pets.go':[('damage.Target[0] == dbcenums.TARGET_UNIT_SRC_AREA_ENEMY','(damage.Target[0] == dbcenums.TARGET_UNIT_SRC_AREA_ENEMY || damage.Target[1] == dbcenums.TARGET_UNIT_SRC_AREA_ENEMY)'),
  ('	hunter.AddPet(hp)\n	return hp\n','	hp.PseudoStats.InFrontOfTarget = Held\n	hunter.AddPet(hp)\n	return hp\n'),
  ('		hp.registerAbility(ladder.Highest())\n	}\n','		if core.CharacterLevel >= 60 || ladder.Learned() {\n			hp.registerAbility(ladder.Highest())\n		}\n	}\n	if Growls {\n		hp.registerAbility(spellData.GrowlTriggered.Highest())\n	}\n'),
  ('	case "Scorpid Poison":\n','	case "Growl":\n		config := hp.spellConfig(rank)\n		config.ApplyEffects = func(_ *core.Simulation, _ *core.Unit, _ *core.Spell) {}\n		spell = hp.RegisterSpell(config)\n	case "Scorpid Poison":\n'),
  # It costs no global cooldown: with it, every step decides again.
  ('		if hp.castRandomReady(sim, target) {\n','		if hp.castRandomReady(sim, target) && !Growls {\n')]}
def copy(folder):
    for name in ('go.mod','go.sum','sim','assets','ui/specs/hunter'):
        x=ref/name;(folder/name).parent.mkdir(parents=True,exist_ok=True)
        (shutil.copytree if x.is_dir() else shutil.copy)(x,folder/name)
    for name,pairs in CHANGES.items():
        text=(folder/name).read_text(encoding='utf8')
        for a,b in pairs:
            assert text.count(a)==1,(name,a,text.count(a));text=text.replace(a,b)
        (folder/name).write_text(text,encoding='utf8')
    (folder/'sim/hunter/below.go').write_text(BELOW)
    # The benches of level 60 that tools/setup_reference.sh adds do not know another one.
    for x in (folder/'sim').rglob('*_test.go'):x.unlink()
    (folder/'cmd/low').mkdir(parents=True)
    build(folder)
def build(folder):
    shutil.copy(here/'hunter.go',folder/'cmd/low/main.go')
    subprocess.run(['go','build','-tags=with_db','-o','low','./cmd/low'],cwd=folder,check=True)

# ---- the fights: what is said here, then what each one draws
# The beta (Beta.lua): his mana goes in the first half of the fight, no Wing Clip, no Sniper Shot, and Growl for the pet that holds the creature.
ALONE=dict(spares=True,noClip=True,noSniper=True,growl=True)
PETS=('Cat','Boar','Bear','Wolf','BirdOfPrey','Raptor','Scorpid','WindSerpent','Crab','Bat','Gorilla','Turtle','Tallstrider','CarrionBird','Hyena','Crocilisk','Spider','Fox','CoreHound')
def fights():
    out=[]
    def add(kind,way,level,seed,hands=None,above=0,seconds=20,front=True,pet=None,options={},**more):
        out.append(dict(kind=kind,way=way,level=level,seed=seed,hands=hands,foe=level+above,seconds=seconds,spread=5,front=front,pet=pet or PETS[(seed+level//10)%6],options=options,**more))
    # The beta: one creature of his level, which his pet holds. Who has no pet has it in front of himself.
    for level in (10,14,18,22,26,30,34,38,42,46,50,54,58):
        for way in ('beast','shot'):
            for seed in (1,2) if level%4==2 else (1,):add('alone',way,level,seed,options=ALONE)
        if level>=18:add('alone','lone',level,3,options=ALONE)
        add('alone','strike',level,4+level%3,options=ALONE)
    # The whole list of a raid, from every side, against stronger creatures and weaker ones.
    for level in (10,20,30,40,50):
        for above,way in enumerate(('beast','shot','strike','shot')):add('list',way,level,5+above,above=above,seconds=40 if above%2 else 20)
        for way in ('beast','lone','strike'):add('back',way,level,9,above=3,seconds=40,front=False,pet='Cat')
    for level in (30,40,50):
        for seconds in (20,40):add('weave','weave',level,1+seconds//20,seconds=seconds,front=seconds==20)
    # Two crowds.
    for level in (20,30,45,55):
        for way in ('beast','shot','strike'):add('three',way,level,11,count=3,seconds=40,above=1,pet='Bear' if level%2 else 'Gorilla')
    for level in (24,45):
        for way in ('shot','strike'):add('six',way,level,12,count=6,seconds=40,above=1,pet='CoreHound' if level>40 else 'Bear')
    # Every family, whose blows and skills are its own. A Fox dances every three minutes: with what comes back in two minutes or more.
    for j,pet in enumerate(PETS):add('pet','shot',(12,26,34,46,56)[j%5],1+j%5,above=j%3,seconds=40 if j%2 else 20,front=j%3>0,pet=pet,options=dict(cooldowns=True))
    # What his hands lack, who he is, what he fights, what he carries.
    add('skill','shot',40,1,lack=[10,10,10]);add('skill','strike',40,2,lack=[25,25,25],above=3,seconds=40);add('skill','shot',20,3,lack=[30,30,60])
    add('weaker','shot',40,3,above=-3);add('weaker','strike',20,4,above=-2);add('weaker','beast',55,4,above=-5)
    for level,way,race,mob in ((40,'shot','Dwarf',1),(40,'beast','Troll',1),(50,'lone','WindshaperSkyborne',4),(50,'beast','Orc',7),(30,'strike','Orc',2)):add('kin',way,level,5,race=race,mob=mob,options=dict(cooldowns=True))
    add('hands','shot',30,3,'bare');add('hands','strike',50,3,'one')
    for id,count,level,way in ((161,5,20,'strike'),(162,5,20,'shot'),(163,6,42,'shot'),(489,3,58,'shot'),(186,8,58,'beast'),(186,8,58,'strike')):add('set',way,level,6,set=(id,count),options=ALONE)
    for id,level in ((2291,50),(9372,50),(12243,55),(12583,58)):add('effect','strike',level,5,weapon=id,options=ALONE)
    # Level 60: the creature that looks at the pet, and what no published build shows. The kick shares the cooldown of the shots, a walk in
    # has its Multi-Shot, Barrage strengthens Aimed Shot and Volley, the mark runs out when he has no mana left for another one, and the
    # attack power of a set serves his shots.
    for way,hands in (('beast',None),('shot',None),('lone',None),('strike','dual'),('strike','two'),('weave','dual')):
        add('sixty',way,60,3,hands);add('sixty',way,60,4,hands,above=3,seconds=180,front=False)
    for count in (3,5):add('sixty','shot',60,5,above=3,seconds=60,front=False,count=count)
    for way,id,count,mob in (('shot',41,2,None),('shot',184,3,None),('shot',261,2,6),('strike',184,3,None)):add('sixty',way,60,6,'two',above=3,seconds=60,front=False,set=(id,count),**({'mob':mob} if mob else {}))
    return out
def draw(vm,q):
    """The character of a fight, as tests/low_hunter_refs.json keeps it."""
    lua=vm.globals().lowDraw;way=q.pop('way')
    race,talents,*gear=lua.draw(way,q['level'],q.pop('seed'),q.pop('hands'))
    gear=[list(gear[j:j+3]) for j in range(0,len(gear),3)]
    if 'set' in q:
        worn=list(lua.set(*q.pop('set'),q['level']));worn=[[worn[j],worn[j+1],0] for j in range(0,len(worn),2)]
        gear=[g for g in gear if g[0] not in {w[0] for w in worn}]+worn
    if 'weapon' in q:gear=[g for g in gear if g[0] not in (16,17)]+[[16,q.pop('weapon'),0]]
    q['options']=dict(style=lua.styles[way],pet=q.pop('pet') if way!='lone' else 'PetNone',**q['options'])
    return dict(dict(race=race,talents=talents,gear=sorted(gear)),**q)

# ---- what the reference calls them
LAST=dict(sting=13555,arcane=14287,aimed=20904,multi=2643,sniper=1310786,volley=14295,mark=14325,aspect=14322,beast=1299447,rapid=3045,raptor=14266,mongoose=14271,clip=14268,kick=1317257,immolation=14305,explosive=14317,hawk=1293527)
HABITS=dict(noSting='sting',noArcane='arcane',noAimed='aimed',noVolley='volley',noRapid='rapid',noClip='clip',noSniper='sniper',noTrap=('immolation','explosive'),noMulti='multi')
def asked(vm,r,n,seed):
    g=vm.globals();b,d=low_hunter.sheet(vm,r);p=g.DeltaSimProfiles.build(b,d);assert not p.error,(r,p.error)
    o,known,level=r['options'],g.DeltaSimClasses.active.combat.known(p),r['level'];T=p.talents
    # For each spell that the lists name, at its last rank, the rank of this level: 1, that nobody has, when there is none or when he goes without.
    ids={str(i):known[w].spell if known[w] else 1 for w,i in LAST.items()}
    if level<60:ids['13551']=ids['19434']=1 # the low ranks for the end of his mana
    for key,words in HABITS.items():
        if o.get(key):ids.update({str(LAST[w]):1 for w in ((words,) if isinstance(words,str) else words)})
    for word,talent in (('kick',T.striderKick),('hawk',T.summonHawk),('sniper',T.sniperShot)):
        if not talent:ids[str(LAST[word])]=1
    long=bool(o.get('cooldowns',level>=60 or not r['front']))
    if not long:ids[str(LAST['rapid'])]=1
    has=lambda w:ids[str(LAST[w])]!=1
    lonely=has('multi') and (o.get('multi') or not known.aimed)
    say=lambda v:'true' if v else 'false'
    ammo,quiver=g.DeltaSimClasses.active.combat.supplies(p);held=o.get('pet','PetNone')!='PetNone' and level>=10
    apl={'sv_melee':'melee','sv_weave':'default'}.get(o['style'],'turret')
    return dict(Text=g.DeltaSim.exchange.fight(b,d),Apl=apl,Ids=ids,Ammo=ammo,Quiver=quiver,Lack=r.get('lack') or [0,0,0],
        Vars={'Use Aimed Shot':say(has('aimed')),'Use Multi-Shot':say(has('multi') if apl=='default' else lonely),'Use Arcane Shot':say(has('arcane')),'Use Sniper Shot':say(T.sniperShot and has('sniper')),'Use Summon Hawk':say(T.summonHawk and has('hawk')),
            **({'Pull range':'19','Shoot spot':'19'} if apl=='turret' else {})}, # below level 60 he shoots from where he stands
        Held=bool(r['front'] and held),Front=bool(r['front'] and not held),Growls=bool(o.get('growl') and held),Spares=bool(o.get('spares') and apl=='turret'),Long=long,N=n,Seed=seed)
NAMES={'14':'Main Hand'}
def play(vm,folder,rows,n):
    """All the fights in the reference, a level at a time: its bare character is in the environment."""
    G=vm.globals().DeltaSimGrowth;jobs=[];names=called(vm)
    for level in sorted({r['level'] for r in rows}):
        t=G.bare('Human',level);own=[(j,r) for j,r in enumerate(rows) if r['level']==level and 'dps' not in r]
        env=dict(os.environ,RS_LEVEL=str(level),RS_STR=str(t.str),RS_AGI=str(t.agi),RS_STA=str(t.sta),RS_INT=str(t.int),RS_SPI=str(t.spi),RS_HP=str(t.hp),RS_MANA=str(t.mana),RS_AP=str(t.ap),RS_RAP=str(t.rap),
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
                    who=names(key);by[who]=by.get(who,0)+v[1]
            r.update(dps=round(x['dps'],3),sd=round(x['sd'],2),by={k:round(v,3) for k,v in sorted(by.items(),key=lambda q:-q[1])})
        print('level %d: %d fights of %d each'%(own[0][1]['level'],len(own),n),flush=True)
    with ThreadPoolExecutor(2) as pool:list(pool.map(one,sorted(jobs,key=lambda q:-len(q[0]))))
def called(vm):
    """The name of each technique in the addon."""
    titles=dict(sting='Serpent Sting',arcane='Arcane Shot',aimed='Aimed Shot',multi='Multi-Shot',sniper='Sniper Shot',raptor='Raptor Strike',mongoose='Mongoose Bite',clip='Wing Clip',kick='Strider Kick',immolation='Immolation Trap',
        explosive='Explosive Trap',hawk='Summon Hawk')
    ranks=vm.globals().DeltaSimHunterRanks;out={str(q[1]):titles[w] for w in titles for q in ranks[w].values()};out['75']='Auto Shot'
    for i in (1279721,1279719,1279715):out[str(i)]='Volley'
    skills={str(q[1]):vm.globals().DeltaSimClasses.active.petSkills[w].name for w,l in ranks.pet.items() if w not in('Dash','Dive','Charge') for q in l.values()}
    def name(key):
        unit,_,what=key.rpartition('/');swing=what.startswith('other_id:OtherActionAttack')
        if unit.startswith('Hawk '):return 'Hawk'
        if unit:return 'Pet Attack' if swing else skills.get(what,what)
        if swing:return {'14':'Main Hand','15':'Off Hand'}.get(what.rpartition('tag:')[2],'Auto Shot')
        if what.startswith('other_id:OtherActionShoot'):return 'Auto Shot'
        return 'Lacerating Strikes' if what in LACERATE else out.get(what,what)
    return name
LACERATE=('1310536',)
def make(folder,n,every=False):
    folder.mkdir(parents=True,exist_ok=True)
    if not (folder/'low').exists():copy(folder)
    vm=low_hunter.load();vm.execute((here/'hunter.lua').read_text(encoding='utf8'),name='hunter.lua')
    rows=[draw(vm,q) for q in fights()]
    # A fight already played stays, unless --all asks for each of them again. Its place in the list gave it its luck.
    old=json.loads(low_hunter.REFS.read_text(encoding='utf8')) if low_hunter.REFS.exists() and not every else dict(rows=[])
    if old.get('fights')==n and REVISION in old['source']:
        for r,q in zip(rows,old['rows']):
            if {k:v for k,v in q.items() if k not in ('dps','sd','by')}==r:r.update(q)
    play(vm,folder,rows,n)
    head=dict(source='wowsims/forever %s, a copy that accepts another level (tools/below60/hunter.py)'%REVISION,fights=n)
    text=json.dumps(head)[:-1]+',"rows":[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in rows)+'\n]}\n'
    low_hunter.REFS.write_text(text,encoding='utf8',newline='\n');print(low_hunter.REFS,len(rows),'fights')
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--make',type=Path);ap.add_argument('--fights',type=int,default=40000);ap.add_argument('--all',action='store_true')
    a=ap.parse_args()
    if a.make:make(a.make.resolve(),a.fights,a.all)
    else:low_hunter.gaps(low_hunter.load(),1200,True)
