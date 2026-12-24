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
 'sim/core/spell_outcome.go':[('countHits bool) bool {\n	*chance += result.Target.GetTotalBlockChanceAsDefender','countHits bool) bool {\n	if CharacterLevel < 60 && spell.ProcMask.Matches(ProcMaskRanged) {\n		return false\n	}\n	*chance += result.Target.GetTotalBlockChanceAsDefender')],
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
    return out
def draw(vm,q):
    """The character of a fight, as tests/low_hunter_refs.json keeps it."""
    lua=vm.globals().lowDraw;way=q.pop('way')
    race,talents,*gear=lua.draw(way,q['level'],q.pop('seed'),q.pop('hands'))
    q['options']=dict(style=lua.styles[way],pet=q.pop('pet') if way!='lone' else 'PetNone',**q['options'])
    return dict(dict(race=race,talents=talents,gear=sorted(list(gear[j:j+3]) for j in range(0,len(gear),3))),**q)

# ---- what the reference calls them
LAST=dict(sting=13555,arcane=14287,aimed=20904,multi=2643,sniper=1310786,volley=14295,mark=14325,aspect=14322,beast=1299447,rapid=3045,raptor=14266,mongoose=14271,clip=14268,kick=1317257,immolation=14305,explosive=14317,hawk=1293527)
HABITS=dict(noSting='sting',noArcane='arcane',noAimed='aimed',noVolley='volley',noRapid='rapid',noClip='clip',noSniper='sniper',noTrap=('immolation','explosive'),noMulti='multi')
def asked(vm,r,n,seed):
    g=vm.globals();b,d=low_hunter.sheet(vm,r);p=g.DeltaSimProfiles.build(b,d);assert not p.error,(r,p.error)
    o,known,level=r['options'],g.DeltaSimClasses.active.combat.known(p),r['level'];T=p.talents
    # For each spell that the lists name, at its last rank, the rank of this level: 1, that nobody has, when there is none or when he goes without.
    ids={str(i):known[w].spell if known[w] else 1 for w,i in LAST.items()}
    ids['13551']=ids['19434']=1 # the low ranks for the end of his mana
    for key,words in HABITS.items():
        if o.get(key):ids.update({str(LAST[w]):1 for w in ((words,) if isinstance(words,str) else words)})
    for word,talent in (('kick',T.striderKick),('hawk',T.summonHawk),('sniper',T.sniperShot)):
        if not talent:ids[str(LAST[word])]=1
    long=bool(o.get('cooldowns',not r['front']))
    if not long:ids[str(LAST['rapid'])]=1
    has=lambda w:ids[str(LAST[w])]!=1
    lonely=has('multi') and (o.get('multi') or not known.aimed)
    say=lambda v:'true' if v else 'false'
    ammo,quiver=g.DeltaSimClasses.active.combat.supplies(level,p.options);held=o.get('pet','PetNone')!='PetNone' and level>=10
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
if __name__=='__main__':
    copy(Path(sys.argv[1]).resolve())
