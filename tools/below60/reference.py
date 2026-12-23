"""WoWSims Forever itself, asked for a Rogue below level 60, and the same fights in fight.lua.

The reference only knows level 60. A copy of it accepts another level with three changes, written below: the level, the last
rank that this level can learn, the bare Rogue. This says that both programs draw the same number from the same rules. It says
nothing of the game below level 60, that nobody measured on a Rogue.

    python tools/below60/reference.py                       reference.json again in fight.lua, one minute
    python tools/below60/reference.py --make <empty folder> the fights of the reference again: Go, the protocol already
                                                            generated in .ref/forever (tools/setup_reference.sh)"""
import argparse,json,math,os,shutil,subprocess,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import study

# ---- the copy
CHANGES={'sim/core/constants.go':[('import (\n\t"time"\n','import (\n\t"os"\n\t"strconv"\n\t"time"\n'),('const CharacterLevel = 60\n',"""var CharacterLevel = func() int32 {
	if n, err := strconv.Atoi(os.Getenv("RS_LEVEL")); err == nil && n > 0 {
		return int32(n)
	}
	return 60
}()
""")],
 'sim/core/spelldata/ladder.go':[('	return l.ranks[len(l.ranks)-1]\n}',"""	last := l.ranks[len(l.ranks)-1]
	if core.CharacterLevel >= 60 || l.ranks[0].ID == last.ID {
		return last
	}
	known := l.ranks[0]
	for _, s := range l.ranks {
		if int32(s.SpellLevel) <= core.CharacterLevel {
			known = s
		}
	}
	return known
}""")],
 'sim/core/base_stats.go':[('import (\n','import (\n\t"os"\n\t"strconv"\n\n'),('func init() {\n\tfor class, races',"""func init() {
	if CharacterLevel < 60 {
		read := func(name string) float64 { v, _ := strconv.ParseFloat(os.Getenv(name), 64); return v }
		s := ClassBaseStats[proto.Class_ClassRogue]
		s[stats.Strength], s[stats.Agility], s[stats.AttackPower] = read("RS_STR"), read("RS_AGI"), read("RS_AP")
		ClassBaseStats[proto.Class_ClassRogue] = s
		CritPerAgiMaxLevel[proto.Class_ClassRogue] = read("RS_CRITAGI")
	}
	for class, races""")]}
def copy(folder):
    for name in ('go.mod','go.sum','sim','assets'):
        x=study.ref/name
        (shutil.copytree if x.is_dir() else shutil.copy)(x,folder/name)
    for name,pairs in CHANGES.items():
        text=(folder/name).read_text(encoding='utf8')
        for a,b in pairs:
            assert text.count(a)==1,(name,a);text=text.replace(a,b)
        (folder/name).write_text(text,encoding='utf8')
    (folder/'cmd/below').mkdir(parents=True);shutil.copy(here/'reference.go',folder/'cmd/below/main.go')
    subprocess.run(['go','build','-tags=with_db','-o','below','./cmd/below'],cwd=folder,check=True)

# ---- the fights
SLOTS=[1,2,3,15,5,9,10,6,7,8,11,12,13,14,16,17,18]
POISON=[0,6947,6949,6950,8926,8927,8928]
# Level, then the pieces by slot: swords, maces and axes that only strike, a few pieces with statistics; then two daggers.
WEAR=[(20,{16:5191,17:5191}),(30,{16:13033,17:6692,11:7686,7:6690}),(40,{16:10823,17:10823,7:287009,1:10008}),(50,{16:10838,17:12773,7:9624,11:2262}),(60,{16:12940,17:12939}),
 (50,{16:276738,17:276738,7:9624})]
# The level of the target beside his, seconds, more or less, in front, Slice and Dice.
FIGHTS=[(0,20,5,True,False),(0,20,5,False,True),(2,60,10,False,False),(3,60,10,False,True)]
LUA=r"""
local F,D=DeltaSimBelow60,DeltaSimData
function facts(level)
 local s,a,ap=F.bare(level)
 local function id(name) local r=F.known(name,level);return r>0 and D.ranks[name].ids[r] or 0 end
 return s,a,ap,F.critPerAgi(level),F.known("InstantPoison",level),DeltaSimCharacter.TalentString(road(level)),{SinisterStrike=id("SinisterStrike"),Backstab=id("Backstab"),Eviscerate=id("Eviscerate"),SliceAndDice=id("SliceAndDice"),Shank=id("Shank"),InstantPoison=id("InstantPoison")}
end
function mine(level,above,armor,duration,variation,front,snd,back,stats,mh,oh,n)
 local function arm(id) local i=DeltaSimCatalog.items[id];return {type=i.wt,speed=i.speed,min=i.low,max=i.high,skill=0} end
 local ip=F.known("InstantPoison",level)
 local T=road(level)
 mh,oh=arm(mh),arm(oh)
 -- The sheet of the reference holds what Hack and Slash gives to daggers: fight.lua adds it itself.
 local more=mh.type=="Dagger" and (T.HackAndSlash or 0) or 0
 local x=F.run({level=level,targetLevel=level+above,armor=armor,front=front,duration=duration,variation=variation,ap=stats[3],hit=stats[4],spellHit=stats[5],crit=stats[6]-more,spellCrit=stats[7],agiCrit=stats[2]*F.critPerAgi(level),
  expertise=stats[8],armorPen=stats[9],haste=stats[10],mh=mh,oh=oh,poison={mh=ip,oh=ip},talents=T,snd=snd,builder=back and "bs" or "ss"},n,11)
 return x.dps,x.sd,x.by
end
"""
def spell(i):return {'spellId':{'spellId':i}}
def compare(op,what,v):return {'cmp':{'op':op,'lhs':{what:{}},'rhs':{'const':{'val':v}}}}
def every(*v):return {'and':{'vals':list(v)}}
def any_(*v):return {'or':{'vals':list(v)}}
def rotation(ids,slice,back):
    """The priorities of fight.lua in the words of the reference."""
    out=[]
    if ids['Shank']:out.append((compare('OpLe','currentEnergy','80'),ids['Shank']))
    if slice:out.append((every({'not':{'val':{'auraIsActive':{'auraId':{'spellId':ids['SliceAndDice']}}}}},compare('OpGe','currentComboPoints','1'),compare('OpGt','remainingTime','6s')),ids['SliceAndDice']))
    out.append((any_(compare('OpGe','currentComboPoints','4' if back else '5'),every(compare('OpGe','currentComboPoints','3'),compare('OpLe','remainingTime','6s'))),ids['Eviscerate']))
    out.append((compare('OpLt','currentComboPoints','5'),ids['Backstab' if back else 'SinisterStrike']))
    return json.dumps({'type':'TypeAPL','priorityList':[{'action':{'condition':c,'castSpell':spell(i)}} for c,i in out]})
def machine():
    vm=study.machine();study.setup(vm);vm.execute(LUA);return vm
def make(folder,n):
    folder.mkdir(parents=True,exist_ok=True)
    if not (folder/'below').exists():copy(folder)
    g=machine().globals();armor=study.creatures();rows=[]
    for level,wear in WEAR:
        strength,agility,power,crit,poison,talents,ids=g.facts(level);ids=dict(ids.items())
        items=[wear.get(slot,0) for slot in SLOTS];back=wear[16]==276738
        fights=[f for f in FIGHTS if not (back and f[3])]
        asks=[dict(Items=items,Talents=talents,Rotation=rotation(ids,slice,back),Poison=POISON[poison],Level=level+above,Armor=armor[level+above],Duration=seconds,Variation=more,Front=front,N=n if seconds<60 else n//2)
            for above,seconds,more,front,slice in fights]
        (folder/'list.json').write_text(json.dumps(asks))
        env=dict(os.environ,RS_LEVEL=str(level),RS_STR=str(strength),RS_AGI=str(agility),RS_AP=str(power),RS_CRITAGI=repr(crit))
        got=json.loads(subprocess.run(['./below','list.json'],cwd=folder,env=env,capture_output=True,text=True,check=True).stdout.strip().splitlines()[-1])
        names={str(ids[a]):b for a,b in dict(SinisterStrike='Builder',Backstab='Builder',Eviscerate='Eviscerate',Shank='Shank',InstantPoison='Instant Poison').items()}
        names.update({'other_id:OtherActionAttack tag:14':'Main Hand','other_id:OtherActionAttack tag:15':'Off Hand','other_id:OtherActionAttack tag:13960':'Extra Attack'})
        for (above,seconds,more,front,slice),a,x in zip(fights,asks,got):
            by={}
            for key,v in x['by'].items():
                name=names.get(key);assert name,(level,key);by[name]=round(by.get(name,0)+v,2)
            rows.append(dict(level=level,above=above,armor=a['Armor'],seconds=seconds,more=more,front=front,slice=slice,back=back,mh=wear[16],oh=wear[17],stats=[round(v,4) for v in x['stats']],n=a['N'],dps=round(x['dps'],3),sd=round(x['sd'],2),by=by))
    head=dict(source='wowsims/forever a7ab36f97602f194a3e91378d6ad7e82f8ed7527, a copy that accepts another level (reference.py)')
    text=json.dumps(head)[:-1]+',"rows":[\n'+',\n'.join(json.dumps(r) for r in rows)+'\n]}\n'
    (here/'reference.json').write_text(text,encoding='utf8',newline='\n')
def replay(detail):
    vm=machine();g=vm.globals();rows=json.loads((here/'reference.json').read_text(encoding='utf8'))['rows'];gaps=[];parts={}
    for r in rows:
        dps,sd,by=g.mine(r['level'],r['above'],r['armor'],r['seconds'],r['more'],r['front'],r['slice'],r['back'],vm.table_from(r['stats']),r['mh'],r['oh'],r['n'])
        gap=100*(dps/r['dps']-1);gaps.append((abs(gap),r['level']))
        print('level %d against %d, %d s, %-8s %-14s %-8s WoWSims %7.2f   fight.lua %7.2f   %+.2f %% (chance %.2f)'%(r['level'],r['level']+r['above'],r['seconds'],'in front' if r['front'] else 'behind','Slice and Dice' if r['slice'] else 'Eviscerate','daggers' if r['back'] else '',r['dps'],dps,gap,100*math.hypot(r['sd']/r['dps'],sd/dps)/r['n']**.5))
        for name,v in r['by'].items():parts.setdefault(name,[]).append(abs(by[name]-v)/r['dps']*100)
        if detail:print('    '+'   '.join('%s %.2f | %.2f'%(k,v,by[k] or 0) for k,v in sorted(r['by'].items())))
    below=[g for g,level in gaps if level<60]
    print('%d fights below level 60: %.2f %% apart on average, %.2f %% at most. At level 60: %.2f %%.'%(len(below),sum(below)/len(below),max(below),sum(g for g,l in gaps if l==60)/max(1,sum(l==60 for _,l in gaps))))
    print('By technique, in points of the DPS: '+', '.join('%s %.2f'%(k,sum(v)/len(v)) for k,v in sorted(parts.items())))
    return max(below)<1
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--make',type=Path);ap.add_argument('--fights',type=int,default=20000);ap.add_argument('--detail',action='store_true')
    a=ap.parse_args()
    if a.make:make(a.make.resolve(),a.fights)
    sys.exit(0 if replay(a.detail) else 1)
