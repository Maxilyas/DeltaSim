"""Every rank of the techniques that a Warrior who deals damage fights with, for the levels below 60: DeltaSim/WarriorRanks.lua.

    python tools/warrior_ranks.py            write it again from .ref/forever
    python tools/warrior_ranks.py --check    say whether the file is the one of that revision, and whether DeltaSim/Growth.lua
                                             strikes as hard as the creatures of the game

Two files of the reference say everything: sim/warrior/spell_data_auto_gen.go names the ranks of each technique, and
sim/core/spelldata/spells_auto_gen.go their rows. A rank that a book of a raid teaches (book_ranks.go) is left out: nobody
below level 60 has it. What a rank never changes stays in the engine: the cost, the cooldown, the duration of the window that a
dodge opens. One that did change would stop everything here. DELTASIM_REFERENCE names another checkout. Read by
DeltaSim/WarriorCombat.lua (D.known)."""
import os,re,subprocess,sys
from fractions import Fraction
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import eol
root=Path(__file__).resolve().parents[1]
ref=Path(os.getenv('DELTASIM_REFERENCE') or root/'.ref/forever')
out=root/'DeltaSim/WarriorRanks.lua'
data=(ref/'sim/core/spelldata/spells_auto_gen.go').read_text(encoding='utf8')
marks=[(int(m[1]),m.start()) for m in re.finditer(r'^\t\{ID: (\d+), Name: ',data,re.M)]
place={spell:(at,marks[j+1][1] if j+1<len(marks) else len(data)) for j,(spell,at) in enumerate(marks)}
def number(word,text):
    m=re.search(r'\b'+word+r': (-?[\d.]+(?:e-?\d+)?)',text)
    return float(m[1]) if m else 0.
def row(spell):
    """The level that teaches it, the last level that adds to it, what it costs, its times in seconds, its effects by index."""
    text=data[slice(*place[spell])];head=text.split('\n',1)[0]
    effects={int(number('Index',e)):dict(kind=re.search(r'Type: dbcenums\.(\w+)',e)[1],points=number('BasePoints',e),gain=round(number('PPL',e),4),power=round(number('APCoef',e),4),period=number('PeriodMs',e)/1000,chain=round(number('ChainAmp',e),4),spread=Fraction(number('Variance',e)).limit_denominator(1000))
        for e in re.findall(r'\{ID: \d+, SpellID: \d+,(.*)\},',text) if 'Type: ' in e}
    level,first=(int(number(w,head)) for w in ('SpellLevel','BaseLevel'))
    assert level==first,(spell,'grows from another level than the one that teaches it')
    rage=re.search(r'\{Type: 1, Cost: (\d+)\}',text)
    return dict(level=level,last=int(number('MaxLevel',head)) or 99,rage=int(rage[1])//10 if rage else 0,cd=max(number('CooldownMs',head),number('CategoryCooldownMs',head))/1000,
        cast=number('CastTimeMs',head)/1000,lasts=number('DurationMs',head)/1000,effects=effects)
ladders=dict(re.findall(r'^\t(\w+):\s+spelldata\.Ranked\(([\d, ]+)\)',(ref/'sim/warrior/spell_data_auto_gen.go').read_text(encoding='utf8'),re.M))
books=set(map(int,re.findall(r'^\t(\d+): true',(ref/'sim/core/spelldata/book_ranks.go').read_text(encoding='utf8'),re.M)))
def ladder(name):return [i for i in map(int,ladders[name].split(',')) if i not in books]
def only(spell,kind):
    found=[e for e in row(spell)['effects'].values() if e['kind']==kind]
    assert len(found)==1,(spell,kind,found);return found[0]
WEAPON,NORMAL='E_WEAPON_DAMAGE_NOSCHOOL','E_NORMALIZED_WEAPON_DMG'
def points(kind):
    def read(spell):
        e=only(spell,kind);assert e['gain']==0==e['power'],spell;return [e['points']]
    return read
def execute(spell):
    # The dummy effect holds the damage, and ten times its amplitude is what a point of the rage that is left adds (execute.go).
    e=row(spell)['effects'][0];assert e['kind']=='E_DUMMY';return [e['points'],round(10*e['chain'],4)]
def rend(spell):
    # Each tick also takes 2 % of the attack power of its moment (rend.go).
    e=only(spell,'E_APPLY_AURA');assert (e['period'],e['power'])==(3,.02),spell;return [e['points'],row(spell)['lasts']]
def mortal(spell):
    assert only(spell,'E_WEAPON_PERCENT_DAMAGE')['points']==150,spell;return points(NORMAL)(spell)
def thirst(spell):
    assert row(spell)['effects'][1]['points']==45,spell;return [row(spell)['effects'][0]['points']] # and 45 % of the attack power
def shout(spell):
    e=only(spell,'E_APPLY_AURA');return [e['points'],e['gain'],row(spell)['last']]
def sunder(spell):return [-row(spell)['effects'][0]['points']]
def charge(spell):return [only(spell,'E_ENERGIZE')['points']/10]
def nothing(spell):return []
def blow(share):
    # The least that it deals and how much further the roll goes (effect.go, RollAt), beside a share of the attack power.
    def read(spell):
        e=only(spell,'E_SCHOOL_DAMAGE');assert (e['gain'],e['power'])==(0,share),spell
        return [round(float(Fraction(e['points'])*(1-e['spread']/2)),7),round(float(Fraction(e['points'])*e['spread']),7)]
    return read
def clap(spell):
    assert row(spell)['effects'][1]['points']==-20,spell;low,span=blow(.07)(spell);assert span==0;return [low,row(spell)['lasts']]
def block(spell):
    assert only(spell,'E_APPLY_AURA')['points']==75 and row(spell)['lasts']==7,spell;return []
def whirl(spell):
    assert only(spell,NORMAL)['points']==0;return []
# The word of the engine, the ladder, its numbers, what the engine takes for every rank (rage, cooldown, cast), what it is.
RANKS=[('heroic','HeroicStrike',points(WEAPON),(15,0,0),'Heroic Strike: added to the weapon'),
 ('cleave','Cleave',points(WEAPON),(20,0,0),'Cleave: added to the weapon'),
 ('execute','Execute',execute,(15,0,0),'Execute: its damage, then what each point of the rage that is left adds'),
 ('rend','Rend',rend,(10,0,0),'Rend: a tick, then how long it lasts'),
 ('hamstring','Hamstring',lambda i:[row(i)['effects'][0]['points']],(10,0,0),'Hamstring'),
 ('overpower','Overpower',points(NORMAL),(5,5,0),'Overpower: added to the weapon'),
 ('slam','Slam',points(WEAPON),(15,15,1.5),'Slam: added to the weapon'),
 ('sunder','SunderArmor',sunder,(15,0,0),'Sunder Armor: the armor that each one takes away'),
 ('shout','BattleShout',shout,(10,0,0),'Battle Shout: its attack power, what a level adds, the last level that does'),
 ('mortal','MortalStrike',mortal,(30,6,0),'Mortal Strike: added to the weapon, then half as much again'),
 ('thirst','Bloodthirst',thirst,(30,6,0),'Bloodthirst: beside 45 % of the attack power'),
 ('whirlwind','Whirlwind',whirl,(25,10,0),'Whirlwind'),
 ('charge','Charge',charge,(0,15,0),'Charge: the rage that it gives'),
 ('bloodrage','Bloodrage',nothing,(0,60,0),'Bloodrage'),
 ('fury','BerserkerRage',nothing,(0,30,0),'Berserker Rage'),
 ('reckless','Recklessness',nothing,(0,1800,0),'Recklessness'),
 ('berserker','BerserkerStance',nothing,(0,1,0),'Berserker Stance'),
 ('bash','ShieldSlam',blow(0),(20,6,0),'Shield Slam: the least that it deals beside twice the block value, then how much further its roll goes'),
 ('revenge','Revenge',blow(.25),(5,5,0),'Revenge: the same, beside a quarter of the attack power'),
 ('clap','ThunderClap',clap,(20,6,0),'Thunder Clap: its damage beside .07 of the attack power, then how long it slows'),
 ('guard','ShieldBlock',block,(10,5,0),'Shield Block'),
 ('tactics','TacticalMastery',lambda i:[row(i)['effects'][0]['points']],(0,0,0),'Tactical Mastery: the rage that a change of stance leaves')]
def plain(v):return '%d'%v if v==int(v) else ('%.7f'%v).strip('0')
def text():
    sha=subprocess.run(['git','rev-parse','HEAD'],cwd=ref,capture_output=True,text=True,check=True).stdout.strip()
    lines=['-- Generated by tools/warrior_ranks.py from WoWSims Forever %s (MIT)'%sha,
     '-- The ranks of the techniques of his fights, the first one first. A rank: its spell, the level that teaches it, then its numbers.',
     'if not DeltaSimClasses.active or DeltaSimClasses.active.key~="WARRIOR" then return end','DeltaSimWarriorRanks={']
    for word,name,numbers,same,what in RANKS:
        rows=[]
        for i in ladder(name):
            r=row(i);assert (r['rage'],r['cd'],r['cast'])==same,(name,i,(r['rage'],r['cd'],r['cast']),same)
            rows.append('{'+','.join(map(plain,(i,r['level'],*numbers(i))))+'}')
        levels=[int(x.strip('{}').split(',')[1]) for x in rows]
        assert levels==sorted(levels),(name,'ranks out of order')
        lines+=['-- '+what,word+'={'+','.join(rows)+'},']
    return '\n'.join(lines)+'\n}\n'
def creatures():
    """What a creature of each level deals in a second before any armor (CreatureStatsByLevel), as DeltaSim/Growth.lua writes it."""
    game=re.findall(r'^\t(\d+):\s+\{Health: [\d.]+, Armor: [\d.]+, AutoAttackDps: ([\d.]+)',(ref/'sim/core/base_stats_auto_gen.go').read_text(encoding='utf8'),re.M)
    assert [int(a) for a,_ in game]==list(range(1,64));return [round(float(b),2) for _,b in game]
if __name__=='__main__':
    new=text()
    if '--check' in sys.argv:
        same=out.exists() and eol.read(out)==new
        print('WarriorRanks.lua','is up to date' if same else 'is not the one of '+str(ref.name))
        held=re.search(r'local blows=\{(.*?)\}',eol.read(root/'DeltaSim/Growth.lua'),re.S)
        alike=bool(held) and [float(x) for x in held[1].split(',')]==creatures()
        print('Growth.lua','strikes as the creatures of the game' if alike else 'does not hold the blows of the creatures: '+','.join(map(plain,creatures())))
        sys.exit(0 if same and alike else 1)
    eol.write(out,new,crlf=False);print('WarriorRanks.lua',len(new),'characters')
