"""Every rank of the spells that a Paladin fights with, for the levels below 60: DeltaSim/PaladinRanks.lua.

    python tools/paladin_ranks.py            write it again from .ref/forever
    python tools/paladin_ranks.py --check    say whether the file is the one of that revision

Two files of the reference say everything: sim/paladin/spell_data_auto_gen.go names the ranks of each spell, and
sim/core/spelldata/spells_auto_gen.go their rows. A rank that a book of a raid teaches (book_ranks.go) is left out: nobody
below level 60 has it. DELTASIM_REFERENCE names another checkout. Read by DeltaSim/PaladinCombat.lua (D.ranks)."""
import math,os,re,subprocess,sys
from pathlib import Path
import eol
root=Path(__file__).resolve().parents[1]
ref=Path(os.getenv('DELTASIM_REFERENCE') or root/'.ref/forever')
out=root/'DeltaSim/PaladinRanks.lua'
data=(ref/'sim/core/spelldata/spells_auto_gen.go').read_text(encoding='utf8')
marks=[(int(m[1]),m.start()) for m in re.finditer(r'^\t\{ID: (\d+), Name: ',data,re.M)]
place={spell:(at,marks[j+1][1] if j+1<len(marks) else len(data)) for j,(spell,at) in enumerate(marks)}
def number(word,text):
    m=re.search(r'\b'+word+r': (-?[\d.]+(?:e-?\d+)?)',text)
    return float(m[1]) if m else 0.
def row(spell):
    """The level that teaches it, the last level that adds to it, its mana, its share of the base mana, its effects by index."""
    text=data[slice(*place[spell])];head=text.split('\n',1)[0];power=re.search(r'Powers: \[\]Power\{\{(.*?)\}\}',text)
    effects={int(number('Index',e)):dict(kind=re.search(r'Type: dbcenums\.(\w+)',e)[1],points=number('BasePoints',e),gain=round(number('PPL',e),4),width=number('Variance',e),share=round(number('SPCoef',e),4))
        for e in re.findall(r'\{ID: \d+, SpellID: \d+,(.*)\},',text) if 'Type: ' in e}
    level,first,last=(int(number(w,head)) for w in ('SpellLevel','BaseLevel','MaxLevel'))
    assert level==first,(spell,'grows from another level than the one that teaches it')
    return dict(level=level,last=last or 99,mana=int(number('Cost',power[1])) if power else 0,percent=number('CostPct',power[1]) if power else 0,effects=effects)
ladders=dict(re.findall(r'^\t(\w+):\s+spelldata\.Ranked\(([\d, ]+)\)',(ref/'sim/paladin/spell_data_auto_gen.go').read_text(encoding='utf8'),re.M))
books=set(map(int,re.findall(r'^\t(\d+): true',(ref/'sim/core/spelldata/book_ranks.go').read_text(encoding='utf8'),re.M)))
def ladder(name):return [i for i in map(int,ladders[name].split(',')) if i not in books]
def only(spell,kind):
    found=[e for e in row(spell)['effects'].values() if e['kind']==kind]
    assert len(found)==1,(spell,kind,found);return found[0]
def roll(e):
    """The two ends of a roll and what a level adds: the points spread by half the variance, rounded to a whole number (effect.go, RollAt)."""
    side=e['points']*e['width']/2
    low,high=math.floor(e['points']-side+.5),math.ceil(e['points']+side-.5)
    assert abs(low+high-2*e['points'])<1e-9,(e,'does not roll around its points')
    return low,high-low,e['gain']
SPELL_SHARE=.429 # what the fights add of the spell power to each of these (PaladinCombat.lua)
def school(spell):
    e=only(spell,'E_SCHOOL_DAMAGE');assert e['share']==SPELL_SHARE,(spell,e['share']);return e
def righteous(i):
    # What a swing deals is the second number of its judgement, in hundredths for each second of the weapon (seal_of_righteousness.go).
    judged=int(row(i)['effects'][2]['points']);e=row(judged)['effects'][2]
    assert row(judged)['last']==row(i)['last'] and e['points']==int(e['points']) and e['gain']==int(e['gain'])
    return *roll(school(judged)),e['points'],e['gain']
def command(i):
    # The judgement names the spell that hurts, which states what a stunned target takes: twice the usual (seal_of_command.go).
    judged=int(row(row(i)['effects'][2]['points'])['effects'][0]['points'])
    assert row(judged)['last']==row(i)['last'];return roll(school(judged))
def crusader(i):return row(int(row(i)['effects'][2]['points']))['effects'][0]['points'],row(i)['effects'][0]['points'],row(i)['effects'][0]['gain'],row(i)['effects'][1]['points']
def strike(i):
    e=only(i,'E_NORMALIZED_WEAPON_DMG');assert e['share']==SPELL_SHARE
    return *roll(e),only(i,'E_WEAPON_PERCENT_DAMAGE')['points']
ticks=dict(zip(ladder('Consecration'),ladder('ConsecrationTriggered')))
def ground(i):
    # The first enemies inside take both amounts, and the second one alone has a share of the spell power (consecration.go).
    e=row(ticks[i])['effects'];assert e[0]['share']==0 and e[1]['share']==.042 and row(i)['effects'][2]['points']==4
    return e[0]['points']+e[1]['points'],e[0]['points']
shocks={row(i)['level']:i for i in ladder('HolyShockTriggered') if any(e['kind']=='E_SCHOOL_DAMAGE' for e in row(i)['effects'].values())}
def shock(i):return roll(school(shocks[row(i)['level']]))
def plain(i):return roll(school(i))
def fury(i):
    # The seal names its judgement, which can grow from another level than its own, and the spell of its swings (seal_of_fury.go).
    q=row(i);judged=row(int(q['effects'][2]['points']));e,hit=judged['effects'][0],row(trigger(i))['effects'][0]
    assert (e['share'],hit['share'],hit['width'])==(.352,.082,0),i
    return hit['points'],e['points'],e['gain'],round(e['width'],7),judged['level'],judged['last']
def trigger(i):return int(re.search(r'RefIDs: \[\]int32\{(\d+)',data[slice(*place[i])])[1])
def shield(i):
    e=row(i)['effects'];assert (e[0]['points'],e[1]['share'])==(30,.065),i;return e[1]['points'],
def aura(i):return row(i)['effects'][0]['points'],
SPELLS=[('righteous','SealOfRighteousness',righteous,'Seal of Righteousness: its judgement, then a swing in hundredths a second of the weapon and what a level adds'),
 ('command','SealOfCommand',command,'Seal of Command: its judgement on a stunned target, twice the usual one'),
 ('crusader','SealOfTheCrusader',crusader,'Seal of the Crusader: the Holy damage that its judgement adds, the attack power of the seal, what a level adds to it, the haste'),
 ('strike','HolyStrike',strike,'Holy Strike: then its share of the weapon, in per cent'),
 ('ground','Consecration',ground,'Consecration, a second: on the first four enemies, on the others'),
 ('exorcism','Exorcism',plain,'Exorcism'),('hammer','HammerOfWrath',plain,'Hammer of Wrath'),('shock','HolyShock',shock,'Holy Shock'),
 # What only a tank casts (PaladinTank.lua).
 ('fury','SealOfFury',fury,'Seal of Fury: a swing, then its judgement: its points, what a level adds, how far it rolls, the level that it grows from and the last one that counts'),
 ('shield','HolyShield',shield,'Holy Shield: each blow that it blocks'),('aura','RetributionAura',aura,'Retribution Aura')]
def text():
    sha=subprocess.run(['git','rev-parse','HEAD'],cwd=ref,capture_output=True,text=True,check=True).stdout.strip()
    judgement,favor=row(int(ladders['Judgement'])),row(int(ladders['DivineFavor']))
    lines=['-- Generated by tools/paladin_ranks.py from WoWSims Forever %s (MIT)'%sha,
     '-- The ranks of the spells of his fights, the first one first. A rank: its spell, the level that teaches it, its mana, the last level',
     '-- that adds to it, then its numbers. A roll is written low, width, and what each level above the first adds to both ends.',
     'if not DeltaSimClasses.active or DeltaSimClasses.active.key~="PALADIN" then return end',
     'DeltaSimPaladinRanks={',
     # Seal of Righteousness that every Paladin is born with has a number of its own, and the same points.
     'born=20154,judgement={level=%d,percent=%g},favor={percent=%g}, -- in per cent of the mana that the level gives'%(judgement['level'],judgement['percent'],favor['percent'])]
    first,start=row(20154)['effects'][0],row(ladder('SealOfRighteousness')[0])['effects'][0]
    assert (first['points'],first['gain'])==(start['points'],start['gain'])
    for word,name,numbers,what in SPELLS:
        rows=[]
        for i in ladder(name):
            r=row(i);rows.append('{'+','.join('%d'%v if v==int(v) else ('%.7f'%v).strip('0') for v in (i,r['level'],r['mana'],r['last'],*numbers(i)))+'}')
        assert [int(x.split(',')[1]) for x in rows]==sorted(int(x.split(',')[1]) for x in rows),(name,'ranks out of order')
        lines+=['-- '+what,word+'={'+','.join(rows)+'},']
    return '\n'.join(lines)+'\n}\n'
if __name__=='__main__':
    new=text()
    if '--check' in sys.argv:
        same=out.exists() and eol.read(out)==new
        print('PaladinRanks.lua','is up to date' if same else 'is not the one of '+str(ref.name));sys.exit(0 if same else 1)
    eol.write(out,new,crlf=False);print('PaladinRanks.lua',len(new),'characters')
