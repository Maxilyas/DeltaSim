"""WoWSims Forever itself, asked for a Rogue of any level, and the same fights in the engine of the addon.

The reference only knows level 60. A copy of it accepts another level, with the changes written below: the level, the ranks that he can
have learned by then, the bare Rogue of DeltaSim/Growth.lua, a target that turns round once he has opened from stealth. A small gap says
that both programs draw the same number from the same rules. It says nothing of the game: the sheets of evidence and real fights do.

    python tools/below60/reference.py                       the stored fights again (tests/low_rogue_refs.json), as many as WoWSims
                                                            played: a few minutes. tests/low_rogue.py plays them short
    python tools/below60/reference.py 30 40 --detail        those of these levels only, technique by technique
    python tools/below60/reference.py --make <empty folder> the copy and its fights again: Go, and the protocol already generated in
                                                            .ref/forever (tools/setup_reference.sh). Half an hour
    python tools/below60/reference.py --make <folder> --trace 12 7 Casting   fight 7 of the stored case 12 in WoWSims, the lines with this word"""
import argparse,json,math,os,shutil,subprocess,sys,zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
ref=root/'.ref/forever'
stored=root/'tests/low_rogue_refs.json'
sys.path.insert(0,str(root/'tests'))
os.chdir(root)

# ---- the copy
CHANGES={'sim/core/constants.go':[('import (\n\t"time"\n','import (\n\t"os"\n\t"strconv"\n\t"time"\n'),('const CharacterLevel = 60\n',"""var CharacterLevel = func() int32 {
	if n, err := strconv.Atoi(os.Getenv("RS_LEVEL")); err == nil && n > 0 {
		return int32(n)
	}
	return 60
}()
""")],
 # The last rank that he has learned: RS_UNLEARNED names those that he has not, by spell.
 'sim/core/spelldata/ladder.go':[('import (\n\t"fmt"\n\t"slices"\n','import (\n\t"fmt"\n\t"os"\n\t"slices"\n\t"strconv"\n\t"strings"\n'),
  ('	return l.ranks[len(l.ranks)-1]\n}',"""	last := l.ranks[len(l.ranks)-1]
	if core.CharacterLevel >= 60 || l.ranks[0].ID == last.ID {
		return last
	}
	best := l.ranks[0]
	for _, s := range l.ranks {
		if learned(s) {
			best = s
		}
	}
	return best
}
func learned(s *Spell) bool {
	return int32(s.SpellLevel) <= core.CharacterLevel && !strings.Contains(","+os.Getenv("RS_UNLEARNED")+",", ","+strconv.Itoa(int(s.ID))+",")
}
func (l Ladder) Learned() bool { return slices.ContainsFunc(l.ranks, learned) }""")],
 'sim/core/base_stats.go':[('import (\n','import (\n\t"os"\n\t"strconv"\n\n'),('func init() {\n\tfor class, races',"""func init() {
	if CharacterLevel < 60 {
		read := func(name string) float64 { v, _ := strconv.ParseFloat(os.Getenv(name), 64); return v }
		s := ClassBaseStats[proto.Class_ClassRogue]
		s[stats.Strength], s[stats.Agility], s[stats.Stamina], s[stats.AttackPower], s[stats.Health] = read("RS_STR"), read("RS_AGI"), read("RS_STA"), read("RS_AP"), read("RS_HP")
		ClassBaseStats[proto.Class_ClassRogue] = s
		CritPerAgiMaxLevel[proto.Class_ClassRogue] = read("RS_CRITAGI")
	}
	for class, races""")],
 'sim/rogue/rogue.go':[('import (\n\t"time"\n','import (\n\t"os"\n\t"time"\n'),
  ('	"github.com/wowsims/forever/sim/core/proto"\n','	"github.com/wowsims/forever/sim/core/proto"\n	"github.com/wowsims/forever/sim/core/spelldata"\n'),
  # A technique of which he has no rank is not there at all.
  ('	rogue.registerAmbushSpell()\n	rogue.registerBackstabSpell()\n	rogue.registerEviscerate()\n	rogue.registerExposeArmorSpell()\n	rogue.registerGarrote()\n	rogue.registerRupture()\n'
   '	rogue.registerSinisterStrikeSpell()\n	rogue.registerShank()\n	rogue.registerSliceAndDice()\n	rogue.registerVanishSpell()\n	rogue.registerStealthAura()\n	rogue.registerKickSpell()\n'
   '	rogue.registerFeintSpell()\n	rogue.registerPoised()\n','''	learn := func(ladder spelldata.Ladder, register func()) {
		if ladder.Learned() {
			register()
		}
	}
	learn(spellData.Ambush, rogue.registerAmbushSpell)
	learn(spellData.Backstab.Trained(), rogue.registerBackstabSpell)
	learn(spellData.Eviscerate.Trained(), rogue.registerEviscerate)
	learn(spellData.ExposeArmor, rogue.registerExposeArmorSpell)
	learn(spellData.Garrote, rogue.registerGarrote)
	learn(spellData.Rupture, rogue.registerRupture)
	learn(spellData.SinisterStrike, rogue.registerSinisterStrikeSpell)
	learn(spellData.Shank, rogue.registerShank)
	learn(spellData.SliceAndDice, rogue.registerSliceAndDice)
	learn(spellData.Vanish, rogue.registerVanishSpell)
	rogue.registerStealthAura()
	learn(spellData.Kick, rogue.registerKickSpell)
	learn(spellData.Feint.Trained(), rogue.registerFeintSpell)
	if int32(poisedPassive.SpellLevel) <= core.CharacterLevel {
		rogue.registerPoised()
	}
'''),
  # Who opens from stealth has come from behind; the creature then turns to him.
  ('		rogue.StealthAura.Deactivate(sim)\n		rogue.AutoAttacks.EnableAutoSwing(sim)\n','''		rogue.StealthAura.Deactivate(sim)
		if rogue.turns {
			rogue.PseudoStats.InFrontOfTarget = true
		}
		rogue.AutoAttacks.EnableAutoSwing(sim)
'''),
  ('func (rogue *Rogue) Reset(sim *core.Simulation) {\n','''func (rogue *Rogue) Reset(sim *core.Simulation) {
	if rogue.turns {
		rogue.PseudoStats.InFrontOfTarget = false
	}
'''),
  ('	HasPvpEnergy              bool\n','	turns                     bool // RS_TURNS: the target turns to him once he has opened\n	HasPvpEnergy              bool\n'),
  ('		Options:   rogueOptions.Options.ClassOptions,\n	}\n','		Options:   rogueOptions.Options.ClassOptions,\n		turns:     os.Getenv("RS_TURNS") == "1",\n	}\n')]}
def copy(folder):
    for name in ('go.mod','go.sum','sim','assets'):
        x=ref/name
        (shutil.copytree if x.is_dir() else shutil.copy)(x,folder/name)
    for name,pairs in CHANGES.items():
        text=(folder/name).read_text(encoding='utf8')
        for a,b in pairs:
            assert text.count(a)==1,(name,a);text=text.replace(a,b)
        (folder/name).write_text(text,encoding='utf8')
    # The benches of level 60 that tools/setup_reference.sh adds do not know another one.
    for x in (folder/'sim').rglob('*_test.go'):x.unlink()
    (folder/'cmd/below').mkdir(parents=True);shutil.copy(here/'reference.go',folder/'cmd/below/main.go')
    subprocess.run(['go','build','-tags=with_db','-o','below','./cmd/below'],cwd=folder,check=True)

# ---- the characters
ARMS=[('Sword','Sword'),('Mace','Dagger'),('Dagger','Dagger'),('Sword',False),('Axe','Sword'),('Fist','Mace'),('Dagger','Sword'),('Sword','Axe')]
WAYS=dict(combat='00530320201-3200132202012321551',daggers='005303002-3203030202012321351-005',death='005320012-320002-025210231321101151',mutilate='00530311231251031-32030302020103-001')
def cases():
    """What to draw (tests/low_cases.lua, L.draw), where the target stands and for how long. In front of one creature most often."""
    out=[]
    # The usual ones: every kind of weapon, the way of who levels, the known builds, any talents, a creature of 0 to 3 levels more.
    for level in (10,20,30,40,50):
        for j in range(12):
            arms,off=ARMS[(j+level//10)%8]
            way=[None,None,j//4+1,list(WAYS)[(j//4+level//10)%4]][j%4]
            if way=='mutilate' and level>=40:arms,off='Dagger','Dagger'
            x=dict(at=level,n=j+1,arms=arms,off=off,above=(j+j//4)%4,front=j%3<2,duration=40 if j%4>1 else 20,count=3 if j%6==5 else 1,effect=j%5==4)
            if isinstance(way,int):x['tree']=way
            elif way:x['code']=WAYS[way]
            if level>=20:x['poisons']=dict(mh='IP',oh='IP' if j%2 or level<30 else 'DP')
            out.append(x)
    def add(at,arms='Sword',off='Sword',**x):out.append(dict(dict(at=at,n=100+len(out),arms=arms,off=off,above=len(out)%3,front=True,duration=20,count=1,poisons=dict(mh='IP',oh='IP')),**x))
    # Before the talents, before the second weapon.
    for at,off in ((1,False),(4,False),(7,False),(9,'Dagger')):add(at,'Dagger' if at==4 else 'Sword',off,poisons=None)
    # Each rank of the two poisons, on both hands.
    for at in (28,36,44,52,59):add(at,duration=40,front=at%8==4)
    for at in (30,38,46,54):add(at,'Dagger','Dagger',duration=40,front=at%8==6,poisons=dict(mh='DP',oh='DP'))
    # Backstab from behind, at every other rank of it.
    for at in (5,12,22,28,36,44,55):add(at,'Dagger','Dagger' if at%8 else 'Sword',front=False,code=WAYS['daggers'],options=dict(backstab=True),duration=40)
    # Hemorrhage, Garrote through Ghostly Strike, Death Mark: their short fights and their long ones.
    for at,seconds,front in ((31,20,True),(36,40,False),(42,60,True),(48,20,True),(56,40,False),(58,60,True)):add(at,'Mace' if at%4 else 'Dagger','Dagger',code=WAYS['death'],duration=seconds,front=front)
    # He opens from stealth, then the creature turns to him; or he stays behind it.
    for at in (14,24,41,57):add(at,options=dict(stealth=True))
    for at in (19,35,51):add(at,'Dagger','Dagger',options=dict(stealth=True,ambush=True),front=at==35,duration=40)
    # Slice and Dice.
    for at,seconds in ((12,40),(27,20),(43,60),(55,20)):add(at,options=dict(useSnD=True),duration=seconds,tree=1)
    # Weapons that do something.
    for at in (18,25,33,41,48,57):add(at,ARMS[at%8][0],'Dagger',effect=True,offEffect=True,duration=40,front=at%2==1)
    # What comes back in minutes, for who keeps it for this fight.
    for at in (41,54):add(at,options=dict(cooldowns=True),race=['Orc','Troll'][at%2])
    # Points of weapon skill that are missing, ranks that he has not bought, other habits.
    for at,lack in ((16,(12,3)),(34,(4,20)),(52,(25,0))):add(at,lack=lack)
    add(33,unlearned=[1760,8623,8639,1329283]);add(47,'Dagger','Dagger',unlearned=[11293,11279,8624,1943,8639,8640,11273],front=False,duration=40)
    add(38,options=dict(ruptureMode=1),duration=60);add(46,options=dict(evisCP=4),duration=60)
    return out
def table(vm,d):
    if isinstance(d,dict):return vm.table_from({k:table(vm,v) for k,v in d.items() if v is not None})
    if isinstance(d,(list,tuple)):return vm.table_from([table(vm,v) for v in d])
    return d
def plain(v):return {str(k):plain(x) for k,x in v.items()} if hasattr(v,'items') else v
def machine():
    """The engine alone: Beta.lua would ask the client what a sheet says of itself here, the ranks and the skill that are missing."""
    import modules,ui
    vm=modules.load('ROGUE',{'Profiles.lua':'lowBuild=DeltaSimProfiles.build'});vm.execute('DeltaSimProfiles.build=lowBuild')
    vm.globals().DeltaSimArmory.extend()
    vm.execute(ui.read('tests/low_cases.lua'),name='low_cases')
    return vm
def draw(vm,x):
    """The sheet of a case as it is stored."""
    g=vm.globals();level=x['at'];enemy=level+x['above'];seconds=x['duration']
    b=g.lowCases.draw(x['n'],level,table(vm,{k:x[k] for k in ('arms','off','effect','offEffect','tree','code','poisons','options','race') if x.get(k) is not None}))
    row=dict(at=level,race=b.race,code=g.DeltaSimCharacter.TalentString(b.talents),gear=plain(b.gear),ench=plain(b.ench),suffix=plain(b.suffix),poisons=plain(b.poisons),options=plain(b.options),
        lack={'16':x['lack'][0],'17':x['lack'][1]} if 'lack' in x else {},unlearned=x.get('unlearned') or {},
        fight=dict(level=enemy,armor=g.DeltaSimGrowth.creature(enemy),front=x['front'],count=x['count'],duration=seconds,variation=5 if seconds<60 else 10))
    return {k:v for k,v in row.items() if v!={}}

# ---- the list of the reference
# The talents that are techniques: one rank, whatever the level. LONG: what comes back in two minutes or more.
TALENTS=(13877,13750,14177,14183,14278,14185,16511,1329326,1259799,1259812,20572)
LONG=(13877,13750,14177,14183,14185,1259799,1259812,20572)
OPTIONS=('useSnD','backstab','stealth','ambush','expose','useVanishGarrote','ambushGhost','ambushVanish','prioSlice') # tools/rotation.py
def const(v):return {'const':{'val':v}}
def points(n):return {'cmp':{'op':'OpGe','lhs':{'currentComboPoints':{}},'rhs':const(str(n))}}
def no(x):return {'not':{'val':x}}
def rotation(h):
    """The list of the page, with what the engine has decided for this fight (Abilities.lua): his ranks, his habits, what he leaves out."""
    a=json.loads((ref/'ui/specs/rogue/dps/apls/default.apl.json').read_text(encoding='utf8'))
    ids=dict(h.ids.items());hidden=set(h.hidden.keys())
    for i in TALENTS:ids[i]=1 if not h.long and i in LONG else i
    for i in hidden:ids[i]=1
    def walk(x):
        if isinstance(x,list):return [walk(v) for v in x]
        if not isinstance(x,dict):return x
        if 'talentIsKnown' in x:return const('false') if x['talentIsKnown']['talentId']['spellId'] in hidden else x
        if isinstance(x.get('spellId'),int):return {'spellId':ids.get(x['spellId'],x['spellId'])}
        return {k:walk(v) for k,v in x.items()}
    for part in ('prepullActions','priorityList','groups','valueVariables'):a[part]=walk(a[part])
    for v,name in zip(a['valueVariables'],OPTIONS):v['value']=const('true' if h[name] else 'false')
    def cast(id):return [q['action'] for q in a['priorityList'] if ids[id]!=1 and q['action'].get('castSpell',{}).get('spellId',{}).get('spellId')==ids[id]]
    [evis]=cast(11300);parts=evis['condition']['and']['vals']
    def named(name):return {'variableRef':{'name':name}}
    if h.evisCP:
        i=next(i for i,p in enumerate(parts) if 'or' in p and '"currentComboPoints": {}}, "rhs": {"const": {"val": "5"}}' in json.dumps(p))
        parts[i]={'or':{'vals':[points(h.evisCP),{'auraIsActive':{'auraId':{'spellId':14177},'includeReactionTime':True}},{'and':{'vals':[named('Fight About to End'),points(3)]}}]}}
    for bleed in cast(11275):
        if h.ruptureMode==1:bleed['condition']={'and':{'vals':[points(4),no({'dotIsActive':{'spellId':{'spellId':ids[11275]}}}),no(named('Fight About to End')),no(named('Expose - Prevent Other Finishers'))]}}
        if h.ruptureMode==2:bleed['condition']=const('false')
    if h.ruptureMode==2:parts[:]=[p for p in parts if '"talentId": {"spellId": 14171}' not in json.dumps(p)] # Serrated Blades wait for Rupture
    # Named by the list and never cast: otherwise the reference presses Vanish by itself, with the other cooldowns.
    if not h.useVanishGarrote:
        for q in cast(1857):q['condition']=const('false')
    if not h.long:a['priorityList']=[q for q in a['priorityList'] if 'autocastOtherCooldowns' not in q['action']]
    if h.openly:
        for q in a['priorityList']:
            if 'autocastOtherCooldowns' in q['action']:q['action'].pop('condition')
        for q in cast(13750)[:1]:q['condition']={'cmp':{'op':'OpLe','lhs':{'currentEnergy':{}},'rhs':const('50')}}
    return json.dumps(a)
def ask(vm,row,n,seed):
    """What the bench reads (reference.go)."""
    g=vm.globals();b,d=g.lowCases.sheet(table(vm,row));h=g.lowCases.habits(b,d)
    lack=row.get('lack',{})
    return dict(Text=g.lowCases.text(b,d),Rotation=rotation(h),Front=h.front and not h.stealth,Turns=h.front and h.stealth,Lack=[lack.get('16',0),lack.get('17',0)],N=n,Seed=seed)
def world(vm,row):
    g=vm.globals();s=g.DeltaSimGrowth.bare('Human',row['at'])
    return dict(os.environ,RS_LEVEL=str(row['at']),RS_STR=str(s.str),RS_AGI=str(s.agi),RS_STA=str(s.sta),RS_AP=str(s.ap),RS_HP=str(s.hp),RS_CRITAGI=repr(g.DeltaSimGrowth.agility(row['at'])),
        RS_UNLEARNED=','.join(map(str,row.get('unlearned',()))))
def size(row):
    """Enough fights for a chance of 0.1 % of the damage."""
    return 500000//row['fight']['duration']
def bench(job):
    folder,key,rows=job;vm=machine()
    asks=[ask(vm,row,size(row),1000+i) for i,row in rows]
    a,b=folder/('list%s.json'%key),folder/('out%s.json'%key)
    a.write_text(json.dumps(asks))
    subprocess.run([str(folder/'below'),str(a),str(b)],cwd=folder,env=world(vm,rows[0][1]),check=True)
    return [(i,x) for (i,_),x in zip(rows,json.loads(b.read_text()))]

# ---- side by side
KEYS=('strength','agility','ap','hit','spellHit','crit','spellCrit','expertise','armorPen','flatPhysicalDamage','hasteMult')
COUNTS=('dps','casts','hits','crits','glances','blocks','misses','dodges','parries','ticks','crits of ticks')
LADDERS='Sinister Strike,Backstab,Eviscerate,Shank,Instant Poison,Deadly Poison,Garrote,Rupture,Hemorrhage,Mutilate,Ambush,Death Mark,Slice and Dice,Vanish,Expose Armor,Adrenaline Rush,Cold Blood,Preparation,Premeditation,Ghostly Strike'.split(',')
def names(vm):
    """What the reference counts under a number, in the words of the engine."""
    out={'other_id:OtherActionAttack tag:14':'Main Hand','other_id:OtherActionAttack tag:15':'Off Hand','other_id:OtherActionAttack tag:13960':'Extra Attack: Hack and Slash','22482':'Blade Flurry','1260198':'Touch of the Grave'}
    for name in LADDERS:
        for i in vm.globals().DeltaSimData.ranks[''.join(w[0].upper()+w[1:] for w in name.split())].ids.values():out.setdefault(str(i),name)
    return out
def sheet(p,want):
    """The statistics that differ. The page of the reference counts what Hack and Slash gives to a dagger in its critical chance."""
    wrong={}
    for key,w in zip(KEYS,want):
        have=p[key]
        if key=='crit' and p.mh.type in ('Dagger','Fist'):have+=p.talents.HackAndSlash or 0
        if abs(have-w)>1e-4:wrong[key]=(have,w)
    return wrong
def label(row,p):
    f=row['fight'];arm=lambda w:w.type if w else '-'
    return '%2d against %d %-6s %-6s %2d s%s %-6s %s %s'%(row['at'],f['level'],arm(p.mh),arm(p.oh),f['duration'],' x3' if f['count']>1 else '   ','front' if f['front'] else 'behind',row.get('code') or 'no talent',
        ' '.join([k if v is True else '%s=%s'%(k,v) for k,v in row.get('options',{}).items() if v]+[k for k in ('lack','unlearned') if k in row]))
def compare(job):
    """Stored fights again: (row number, gap, chance, statistics that differ, text). share: how many of the fights that WoWSims played."""
    rows,share,detail=job;vm=machine();out=[]
    for i,row in rows:
        n=max(50,int(row['n']*share))
        r,p=vm.globals().lowCases.play(table(vm,row),n,zlib.crc32(b'low%d'%i)%900000)
        gap=100*(r.dps/row['dps']-1);chance=100*math.hypot(r.stdev/r.dps/n**.5,row['sd']/row['dps']/row['n']**.5)
        text='%-88s %7.2f | %7.2f  %+.2f %% (chance %.2f)'%(label(row,p),row['dps'],r.dps,gap,chance)
        if detail:
            na=names(vm);want={}
            for k,v in row['by'].items():
                w=want.setdefault(na.get(k,k),[0]*11)
                for j,x in enumerate(v):w[j]+=x
            have={k:[a.dps,a.casts,a.hits,a.crits,a.glance or 0,0,a.miss,a.dodge,0,a.ticks,0] for k,a in r.abilities.items()}
            for k in sorted({*want,*have},key=lambda k:-max(want.get(k,[0])[0],have.get(k,[0])[0])):
                for who,v in (('WoWSims',want.get(k)),('DeltaSim',have.get(k))):
                    if v:text+='\n    %-32s %-8s '%(k,who)+'  '.join('%s %.3f'%(c,x) for c,x in zip(COUNTS,v) if x)
        out.append((i,gap,chance,sheet(p,row['stats']),text))
    return out
def load():return list(enumerate(json.loads(stored.read_text(encoding='utf8'))['rows']))
def parts(rows,n):
    """The same work in several lists, the long ones first."""
    order=sorted(rows,key=lambda r:-r[1]['fight']['duration']*r[1]['n'])
    return [order[j::n] for j in range(n) if order[j::n]]
def replay(levels,detail):
    rows=[(i,r) for i,r in load() if not levels or r['at'] in levels]
    with ProcessPoolExecutor(2) as pool:done=sorted((x for part in pool.map(compare,[(part,1,detail) for part in parts(rows,8)]) for x in part),key=lambda x:x[0])
    at={i:r['at'] for i,r in rows};bands={}
    for i,gap,chance,wrong,text in done:
        print(('%3d  '%i)+text+(' SHEET %s'%wrong if wrong else ''));bands.setdefault(min(5,at[i]//10),[]).append((gap,chance))
    print()
    for band,v in sorted(bands.items()):
        print('levels %d to %d: %3d fights, %.2f %% apart on average (%+.2f %% with the sign), %.2f %% at most, chance %.2f %%'%(max(1,10*band),10*band+9,len(v),sum(abs(g) for g,_ in v)/len(v),sum(g for g,_ in v)/len(v),max(abs(g) for g,_ in v),(sum(c*c for _,c in v)/len(v))**.5))
    gaps=[abs(x[1]) for x in done];wrong=sum(bool(x[3]) for x in done)
    print('%d fights: %.2f %% apart on average, %.2f %% at most; %d sheets differ'%(len(gaps),sum(gaps)/len(gaps),max(gaps),wrong))
    return not wrong and max(gaps)<1.5
def make(folder):
    vm=machine();g=vm.globals()
    known=json.loads(subprocess.run([str(folder/'below'),'effects'],cwd=folder,capture_output=True,text=True,check=True).stdout)
    for k in ('items','enchants'):g.lowCases[k]=vm.table_from({i:True for i in known[k]})
    rows=[draw(vm,x) for x in cases()]
    # One process of the reference for each world: a level, the ranks that are missing there.
    worlds={}
    for i,row in enumerate(rows):worlds.setdefault('%d%s'%(row['at'],'u%d'%i if 'unlearned' in row else ''),[]).append((i,row))
    with ProcessPoolExecutor(2) as pool:
        for part in pool.map(bench,sorted(((folder,k,v) for k,v in worlds.items()),key=lambda j:-len(j[2]))):
            for i,x in part:
                if x.get('Error'):raise SystemExit('case %d: %s'%(i,x['Error'][:2000]))
                rows[i].update(n=size(rows[i]),dps=round(x['DPS'],4),sd=round(x['SD'],3),stats=[round(v,4) for v in x['Stats']],by={k:[round(v,3) for v in w] for k,w in sorted(x['Actions'].items()) if max(w)>=.0005})
            print('level %d: %d fights'%(rows[part[0][0]]['at'],len(part)),flush=True)
    revision=subprocess.check_output(['git','-C',str(ref),'rev-parse','HEAD'],text=True).strip()
    head=dict(source='wowsims/forever %s, a copy that accepts another level (tools/below60/reference.py)'%revision,by=COUNTS,stats=KEYS+('health',))
    stored.write_text(json.dumps(head)[:-1]+',"rows":[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in rows)+'\n]}\n',encoding='utf8',newline='\n')
def trace(folder,i,seed,*words):
    vm=machine();row=load()[int(i)][1]
    (folder/'trace.json').write_text(json.dumps([ask(vm,row,1,1)]))
    subprocess.run([str(folder/'below'),'trace.json','-',*words],cwd=folder,env=dict(world(vm,row),RS_TRACE=seed),check=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('levels',type=int,nargs='*');ap.add_argument('--make',type=Path);ap.add_argument('--detail',action='store_true');ap.add_argument('--trace',nargs='+')
    a=ap.parse_args()
    if a.make:
        folder=a.make.resolve();folder.mkdir(parents=True,exist_ok=True)
        if not (folder/'below').exists():copy(folder)
        if a.trace:trace(folder,*a.trace);sys.exit()
        make(folder)
    sys.exit(0 if replay(a.levels,a.detail) else 1)
