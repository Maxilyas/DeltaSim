"""What one point of Intellect, Spirit or mana every five seconds is worth to a healer, in points of healing.

    python tools/healer.py            the four healers, from level 20 to 60, from the spells of the reference

tests/healers.py keeps what it finds, and holds the weights of Path.lua to it.

Two healers bound every fight. One never lacks mana: only what each spell heals counts for him, and Intellect is no more than
a little critical strike. The other empties his mana: what he heals is his mana divided by what a spell costs, times what it heals.
A real fight stands between them, so DeltaSim plays the middle and says « better » only when both of them agree
(docs/PROGRESSION.md, « La barre du verdict »)."""
import re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
SPELLS=root/'.ref/forever/sim/core/spelldata/spells_auto_gen.go'
# A minute and a half: a boss of a dungeon, or a few groups in a row. AWAY: how much of it passes without a spell of the last five
# seconds, when the whole Spirit gives back mana.
FIGHT,AWAY=90,.35
# The spells that each of them casts, and the share of the Spirit that goes on while he casts, once the talents of his way are taken.
WAYS={'PALADIN.holy':(('Flash of Light','Holy Light'),.30),'PRIEST':(('Flash Heal','Heal','Greater Heal'),.15),
 'DRUID.restoration':(('Healing Touch',),.15),'SHAMAN.restoration':(('Lesser Healing Wave','Healing Wave','Chain Heal'),.15)}
# A plausible healer: Intellect, Spirit and healing of what he wears and is, then the mana of his class before Intellect.
WEARS={20:(55,45,20),30:(85,65,55),40:(120,85,120),50:(155,110,230),60:(230,150,450)}
MANA={'PALADIN.holy':{20:470,30:900,40:1160,50:1400,60:1512},'PRIEST':{20:470,30:760,40:1010,50:1270,60:1436},
 'DRUID.restoration':{20:420,30:680,40:890,50:1100,60:1244},'SHAMAN.restoration':{20:480,30:790,40:1040,50:1300,60:1520}}
CRIT=.0168
def spells():
    out={}
    for block in re.split(r'\n\t(?=\{ID: \d+, Name:)',SPELLS.read_text(encoding='utf-8')):
        name=re.search(r'Name: "([^"]+)"',block);cost=re.search(r'Power\{\{Cost: (\d+)',block)
        heal=re.search(r'\{[^{}]*Type: dbcenums\.E_HEAL\b[^\n]*',block);level=re.search(r'\bSpellLevel: (\d+)',block)
        if not (name and cost and heal and level and 'CastTimeMs' in block):continue
        def of(word):
            m=re.search(word+r': ([-\d.]+)',heal[0]);return float(m[1]) if m else 0
        if of('SPCoef'):out.setdefault(name[1],[]).append((int(level[1]),of('BasePoints'),of('PPL'),of('SPCoef'),int(cost[1])))
    return out
def worth(way,level,known):
    names,casting=WAYS[way]
    intellect,spirit,healing=WEARS[level]
    regen=(.25*min(50,spirit)+.125*max(0,spirit-50))*(AWAY+(1-AWAY)*casting)
    mana=MANA[way][level]+15*intellect-280+regen*FIGHT
    rows=[]
    for name in names:
        ranks=[r for r in known.get(name,()) if r[0]<=level]
        # Heal gives way to Greater Heal.
        if not ranks or name=='Heal' and level>=40:continue
        top=max(ranks);heals=top[1]+top[2]*min(6,level-top[0])+top[3]*healing
        one=top[3]/heals
        # A critical strike heals half as much again. The healer who never lacks mana has only that from Intellect.
        crit=.01*CRIT*(60/level)*.5
        rows.append((name,crit/one,(15/mana+crit)/one,.125*(AWAY+(1-AWAY)*casting)*FIGHT/mana/one,FIGHT/5/mana/one,mana/top[4]))
    return rows
def table():
    known=spells();out={}
    for way in WAYS:
        for level in WEARS:
            rows=worth(way,level,known)
            mean=[sum(r[j] for r in rows)/len(rows) for j in range(1,5)]
            out[way,level]=(rows,mean)
    return out
def main():
    found=table()
    for (way,level),(rows,mean) in found.items():
        print('%-20s %2d  Intellect %.2f to %.2f, middle %.2f   Spirit up to %.2f   mana/5 s up to %.2f   | %s'%(way,level,mean[0],mean[1],(mean[0]+mean[1])/2,mean[2],mean[3],', '.join('%s %.1f (%d spells)'%(r[0],r[2],r[5]) for r in rows)))
if __name__=='__main__':main()
