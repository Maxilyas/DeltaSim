"""The first ranks of the techniques of a Rogue, for the fights before level 60: DeltaSim/RogueRanks.lua.

    python tools/rogue_ranks.py            writes the file again from .ref/forever
    python tools/rogue_ranks.py --check    only says whether it is up to date, and whether Data.lua holds the ranks of the reference

Data.lua already has the level, the cost and the points of every rank. Three things are missing there, that the last ranks alone
need at level 60: how far apart two hits of one rank are, and the ceiling of Death Mark, that the game writes in the text of each rank
only. The rows of the spells are those of the reference (sim/core/spelldata), the texts those that it keeps for its pages.
A rank that grew with the level of who casts it would stop everything here: none does, for a Rogue."""
import json,re,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import eol
root=Path(__file__).resolve().parents[1]
ref=root/'.ref/forever'
file=root/'DeltaSim/RogueRanks.lua'
def rows():
    """Every spell of the reference, by number: level, cost, duration, then the points of each effect, how they spread and grow."""
    src=(ref/'sim/core/spelldata/spells_auto_gen.go').read_text(encoding='utf8')
    marks=list(re.finditer(r'^\t\{ID: (\d+), Name: "([^"]*)"(.*)$',src,re.M))
    def num(key,text):
        m=re.search(r'\b'+key+r': (-?[\d.]+(?:e-?\d+)?)',text);return float(m.group(1)) if m else 0.
    out={}
    for n,m in enumerate(marks):
        body=src[m.start():marks[n+1].start() if n+1<len(marks) else len(src)];line=m.group(3)
        effects=[{k:num(v,e) for k,v in dict(base='BasePoints',gain='PPL',var='Variance',per='PeriodMs',ppr='PointsPerResource').items()} for e in re.findall(r'\{ID: \d+, SpellID: \d+,(.*)\},',body)]
        out[int(m.group(1))]=dict(name=m.group(2),lvl=num('SpellLevel',line),dur=num('DurationMs',line),cd=max(num('CooldownMs',line),num('CategoryCooldownMs',line)),cost=num('Type: 3, Cost',body),effects=effects)
    return out
def data():
    """The ladders of Data.lua: {name: {ids, lvl, cost, dur, cd, e: [{points, var, per, ppr}]}}."""
    text=eol.read(root/'DeltaSim/Data.lua');out={}
    numbers=lambda s:[float(x) for x in re.findall(r'-?[\d.]+(?:e-?\d+)?',s)]
    for m in re.finditer(r'^    (\w+) = \{ ids = \{([^}]*)\}(.*)\},?$',text,re.M):
        line=m.group(3)
        out[m.group(1)]=dict(ids=[int(x) for x in numbers(m.group(2))],**{k:numbers(re.search(r'\b'+k+r' = \{([^}]*)\}',line).group(1)) for k in ('lvl','cost','dur','cd')},
            e=[dict(points=numbers(a),var=float(v),per=float(p),ppr=numbers(r)) for a,v,p,r in re.findall(r'\{([-\d.,e]*) var=([-\d.e]+), per=([-\d.e]+), ppr=\{([^}]*)\}',line)])
    return out
# What a Rogue plays, rank by rank.
PLAYED='SinisterStrike Backstab Eviscerate Shank SliceAndDice Garrote Rupture Ambush ExposeArmor InstantPoison DeadlyPoison Vanish DeathMark Mutilate Hemorrhage GhostlyStrike Riposte BladeFlurry AdrenalineRush'.split()
def compare(spells,ladders):
    """Data.lua against the reference, but for the spread of the first ranks: its rows keep the one of the last."""
    wrong=[]
    for name in PLAYED:
        l=ladders[name]
        for i,id in enumerate(l['ids']):
            r=spells[id]
            for k in ('lvl','cost','dur','cd'):
                if l[k][i]!=r[k]:wrong.append((name,i+1,k,l[k][i],r[k]))
            if len(l['e'])!=len(r['effects']):wrong.append((name,i+1,'effects'))
            for a,b in zip(l['e'],r['effects']):
                assert not b['gain'],(name,i+1,'grows with the level: Engine.lua has no rule for it')
                if (a['points'][i],a['ppr'][i],a['per'])!=(b['base'],b['ppr'],b['per']):wrong.append((name,i+1,a['points'][i],a['ppr'][i],b))
            if i+1==len(l['ids']) and any(abs(a['var']-b['var'])>1e-9 for a,b in zip(l['e'],r['effects'])):wrong.append((name,'spread of the last rank'))
    return wrong
def ceilings(ids):
    """The text of Death Mark gives the most that it stores for each combo point: so many, plus 4 % of the attack power for each."""
    texts=json.loads((ref/'assets/database/tooltips.json').read_text(encoding='utf8'))['spells'];out=[]
    for id in ids:
        found=[tuple(map(float,x)) for x in re.findall(r'\{"a": \[(\d+), \{"a": \[([\d.]+), \{"v": "AP"\}\], "o": "\*"\}\], "o": "\+"\}',json.dumps(texts[str(id)]))]
        first=dict((round(ap/.04),most) for most,ap in found)
        assert sorted(first)==[1,2,3,4,5],(id,found)
        per=first[2]-first[1]
        assert all(first[n]==first[1]+per*(n-1) for n in first),(id,first)
        out.append((first[1]-per,per))
    return out
def text():
    spells,ladders=rows(),data();wrong=compare(spells,ladders)
    if wrong:sys.exit('Data.lua is not the reference any more:\n'+'\n'.join(map(str,wrong)))
    revision=subprocess.check_output(['git','-C',str(ref),'rev-parse','HEAD'],text=True).strip()
    spread=lambda name:'{'+','.join('%.10g'%spells[i]['effects'][0]['var'] for i in ladders[name]['ids'])+'}'
    cap='{'+','.join('{%g,%g}'%c for c in ceilings(ladders['DeathMark']['ids']))+'}'
    assert ceilings(ladders['DeathMark']['ids'])[-1]==(156,245),'death_mark.go'
    return '\n'.join(['-- Generated from wowsims/forever '+revision+' (MIT), tools/rogue_ranks.py',
        '-- What the first ranks of a Rogue need beside Data.lua, for the fights before level 60 (Engine.lua, Abilities.lua).',
        'if DeltaSimClasses and (not DeltaSimClasses.active or DeltaSimClasses.active.key~="ROGUE") then return end',
        'local ranks=DeltaSimData.ranks',
        '-- How far apart two hits of one rank are, in parts of its own points: half of it on each side.',
        'ranks.Eviscerate.spread='+spread('Eviscerate'),'ranks.InstantPoison.spread='+spread('InstantPoison'),
        '-- The most that a Death Mark gives back, before the attack power: so many points, then so many for each combo point.',
        'ranks.DeathMark.cap='+cap])+'\n'
if __name__=='__main__':
    now=text()
    if '--check' in sys.argv:sys.exit(0 if file.exists() and eol.read(file)==now else 'RogueRanks.lua is older than the reference: python tools/rogue_ranks.py')
    eol.write(file,now,crlf=True)
