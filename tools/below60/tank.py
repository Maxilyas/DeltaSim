"""WoWSims Forever itself, asked for a tank below level 60 who stands there and is struck: what tests/low_tank.py compares with
F.outlasts (Foe.lua), the average of a blow and the life it is taken from.

The reference only knows level 60. A copy of it accepts another level with two changes of reference.py, the level and the last rank
that this level can learn, then the bare character (DeltaSim/Growth.lua) and the form of a Druid who is no dire bear yet. This says
that both programs draw the same number from the same rules, not that the game does: 110 dungeons do (docs/AVANT-60.md).

    python tools/below60/tank.py --make <empty folder>      tests/low_tank_refs.json again: Go, the protocol already generated in
                                                            .ref/forever (tools/setup_reference.sh), a few minutes on two cores

DELTASIM_REFERENCE names another checkout of WoWSims. The characters are drawn by tests/low_tank.py, tank.go asks the reference."""
import argparse,json,os,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
os.chdir(root);sys.path[:0]=[str(root/'tests'),str(root/'tools'),str(here)]
import low_tank,reference
ref=Path(os.getenv('DELTASIM_REFERENCE') or root/'.ref/forever')
CHANGES={**{k:reference.CHANGES[k] for k in ('sim/core/constants.go','sim/core/spelldata/ladder.go')},
 'sim/core/base_stats.go':[('import (\n','import (\n\t"os"\n\t"strconv"\n\n'),('func init() {\n\tfor class, races',"""func init() {
	if CharacterLevel < 60 {
		read := func(name string) float64 { v, _ := strconv.ParseFloat(os.Getenv(name), 64); return v }
		class := proto.Class(proto.Class_value["Class"+os.Getenv("RS_CLASS")])
		s := ClassBaseStats[class]
		s[stats.Strength], s[stats.Agility], s[stats.Stamina], s[stats.Health] = read("RS_STR"), read("RS_AGI"), read("RS_STA"), read("RS_HP")
		ClassBaseStats[class] = s
		CritPerAgiMaxLevel[class] = read("RS_CRITAGI")
	}
	for class, races""")],
 'sim/druid/feralbear/feralbear.go':[('druid.New(character, druid.DireBear,','druid.New(character, core.Ternary(core.CharacterLevel < 40, druid.Bear, druid.DireBear),'),
  ('	bear.DireBearFormAura.Activate(sim)\n','	core.Ternary(core.CharacterLevel < 40, bear.BearFormAura, bear.DireBearFormAura).Activate(sim)\n')]}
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
    (folder/'cmd/low').mkdir(parents=True,exist_ok=True);shutil.copy(here/'tank.go',folder/'cmd/low/main.go')
    subprocess.run(['go','build','-tags=with_db','-o','low','./cmd/low'],cwd=folder,check=True)

SLOTS={1:0,2:1,3:2,15:3,5:4,9:5,10:6,6:7,7:8,8:9,11:10,12:11,13:12,14:13,16:14,17:15,18:16}
def asked(r,seed):
    return dict(Class=r['class'],Race={'Scourge':'Undead'}.get(r['race'],r['race']),Talents=r['talents'],Gear=[[SLOTS[a],b] for a,b in r['gear']],Foe=r['foe'],Blow=r['blow'],
        Fury=25780 if r['class']=='PALADIN' and r['level']>=16 else 0,N=2000,Seed=seed)
def make(folder):
    if not (folder/'low').exists():copy(folder)
    else:build(folder)
    rows=low_tank.drawn()
    def one(key):
        own=[(j,r) for j,r in enumerate(rows) if (r['class'],r['level'])==key];name='%s%d'%key;t=own[0][1]['bare']
        env=dict(os.environ,RS_LEVEL=str(key[1]),RS_CLASS=key[0].capitalize(),**{'RS_'+k.upper():repr(v) for k,v in t.items()})
        (folder/(name+'.json')).write_text(json.dumps([asked(r,1000+37*j) for j,r in own]))
        subprocess.run([str(folder/'low'),name+'.json',name+'.out'],cwd=folder,env=env,check=True)
        for (j,r),x in zip(own,json.loads((folder/(name+'.out')).read_text())):
            assert not x.get('error'),(r,x['error'][:600])
            r.pop('bare');r.update(taken=round(x['taken'],3),blows=[round(v,2) for v in x['blows']],life=round(x['life'],1),armor=round(x['armor'],1),agility=x['agility'],strength=x['strength'],stamina=x['stamina'])
    with ThreadPoolExecutor(2) as pool:list(pool.map(one,sorted({(r['class'],r['level']) for r in rows})))
    low_tank.STORED.write_text('[\n'+',\n'.join(json.dumps(r) for r in rows)+'\n]\n',encoding='utf8')
    print(low_tank.STORED.name,len(rows))
if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument('--make',type=Path,required=True)
    make(args.parse_args().make.resolve())
