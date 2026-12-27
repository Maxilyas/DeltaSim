"""The Warlock, the Shadow Priest, the elemental Shaman and the balance Druid at every level (docs/AVANT-60.md): the same fights as WoWSims, no
error at any level, the numbers of the game. The Mage has his own suite (tests/low_mage.py), that holds what the five classes share.

    python tests/low_casters.py --class WARLOCK              every check of one class, under a minute
    python tests/low_casters.py --class WARLOCK --detail     each fight, then each technique, beside the reference
    python tests/low_casters.py --class WARLOCK --jit 60000  as many fights as the reference played, with LuaJIT

tests/low_<class>_refs.json holds the fights of a copy of WoWSims that accepts another level (tools/below60/<class>.py makes them again).
What this suite holds, class by class: the gap to WoWSims, character by character, level by level and technique by technique, and every
statistic of the sheets; no error from level 1 to 59 with any talents, any wand or none, any missing rank and any creature, and the same fight
twice; the last rank that a level learns, or the one before when the client does not know it; what was measured in the game."""
import argparse,json,statistics as st,sys
from pathlib import Path
import low_mage,modules
from low_mage import sheet
CLASSES=('WARLOCK','PRIEST','SHAMAN','DRUID')
def refs(token):return Path('tests/low_%s_refs.json'%token.lower())
WORDS=dict(
 WARLOCK=dict(styles=('wrack','ruin','demoFire','demoShadow','destruction','early'),roles=('affliction','demonology','destruction'),flags=('noAgony','noCorruption','noImmolate','noSiphon','noConflagrate','noShadowburn','noBrand','noCurse','noDoom','noAmplify','cooldowns')),
 PRIEST=dict(styles=('shadow','smite'),roles=('shadow','smite'),flags=('noPain','noPlague','noBlast','noDeath','noFire','penance','embrace','noFocus','cooldowns')),
 SHAMAN=dict(styles=('elemental',),roles=('elemental',),flags=('noFlame','noChain','noEarth','noFireTotem','noSpring','noGroupTotems','noLowRank','noMastery','noNova','noWater','noTide','cooldowns')),
 DRUID=dict(styles=('balance',),roles=('balance',),flags=('noMoonfire','noSwarm','noStarfire','noHurricane','cooldowns')))
def load(token,jit=False):
    vm=low_mage.load(jit,token)
    if token in WORDS:
        for k,v in WORDS[token].items():vm.globals().low.words[k]=vm.table_from(v)
    return vm
def gaps(vm,token,n,detail=False):low_mage.gaps(vm,n,detail,refs=refs(token))

def ranks(vm,least):
    """The last rank of each level, the one before when it is not learned, nothing without any. At level 60 the numbers of the class."""
    g=vm.globals();table={w:[tuple(q.values()) for q in l.values()] for w,l in g.DeltaSimCasterRanks.items() if w!='wands'}
    def known(level,missing=()):return {q[0]:q[1:] for q in (r.split() for r in g.low.known(level,vm.table_from({i:True for i in missing})).split('\n') if r) if q[1]!='nil'}
    for level in range(1,60):
        got=known(level)
        assert {w:int(v[0]) for w,v in got.items() if w in table}=={w:[q[0] for q in l if q[1]<=level][-1] for w,l in table.items() if any(q[1]<=level for q in l)},level
    last=known(59,[l[-1][0] for l in table.values() if l[-1][1]<60])
    for w,l in table.items():
        rest=[q for q in l if q[1]<60];want=(rest[-2][0] if l[-1][1]<60 and len(rest)>1 else rest[-1][0] if l[-1][1]==60 else None) if rest else None
        assert (int(last[w][0]) if w in last else None)==want,(w,last.get(w),want)
    assert not known(59,[q[0] for l in table.values() for q in l])
    # A talent teaches the first rank of its spell under the level of that rank, with its plain points; without it that rank stays unknown.
    fired=dict((g.DeltaSimClasses.active.combat.fires or vm.table_from({})).items()) # a channel whose bolts are another spell
    taught=[w for w,on in (g.DeltaSimClasses.active.combat.taught or vm.table_from({})).items() if on]
    for w in taught:
        first=table[w][0];level=first[1]-3;early=dict((q.split()[0],q.split()[1:]) for q in g.low.known(level,None,vm.table_from({w:1})).split('\n'))
        assert int(early[w][0])==first[0] and w not in known(level),(w,early.get(w))
        points=first[6 if w in fired else 5] if len(first)>8 else 0
        if points:assert abs(float(early[fired.get(w,w)][1])-points)<1e-3,(w,early[w],first)
    # The rows of level 60, written by hand, are the last ranks: the points, the share, the mana, then a tick, its share, how many.
    rows=g.DeltaSimCasters['class'].spells;same=0
    for w,l in table.items():
        row=rows[fired.get(w,w)];q=l[-1]
        if not row:continue
        grown=min(60,q[3])-q[1]
        if w in fired:points,gain,share=q[6],q[7],q[8]
        elif len(q)>=9:points,gain,share=q[5],q[6],q[8]
        else:
            if q[2]>0 and rows[w].cost:assert rows[w].cost==q[2],(w,rows[w].cost,q[2])
            if len(q)>4 and row.base:assert abs(row.base-q[4]-(q[5] if len(q)>5 else 0)*grown)<.01,(w,row.base,q);same+=1
            continue
        if points or row.base:assert abs((row.base or 0)+(row.gain or 0)-points-grown*gain)<.11 and abs((row.coef or 0)-share)<1e-3,(w,row.base,row.gain,row.coef,q)
        if len(q)>11:assert abs(row.dot.tick-q[9]-(q[12] if len(q)>12 else 0)*grown)<.11 and abs(row.dot.coef-q[10])<1e-3 and row.dot.count==q[11],(w,row.dot.tick,row.dot.coef,row.dot.count,q)
        same+=1
        if q[2]>0:assert (rows[w].cost or q[2])==q[2],(w,rows[w].cost,q[2])
    assert same>=least,same
    print('Ranks: the last one of each level, the one before when it is not learned; the %d rows of level 60 are the last ones'%same)

class Table:
    """Fights whose numbers are chosen, to ask one thing of them."""
    def __init__(self,vm):self.vm,g=vm,vm.globals();self.low,self.M,self.E=g.low,g.DeltaSimProfiles,g.DeltaSimEngine
    def sheet(self,level,talents={},options={},race='Human',wand=5071):
        b=self.low.sheet(level,race,'');b.loose=True
        if wand:b.gear[18]=wand
        for k,v in talents.items():b.talents[k]=v
        for k,v in options.items():b.options[k]=v
        return b
    def fight(self,level,talents={},seconds=40,options={},foe=None,race='Human',wand=5071,**p):
        q=self.M.build(self.sheet(level,talents,options,race,wand),self.low.settings(seconds,0,foe or level));assert not q.error,q.error
        for school in ('arcane','fire','frost','holy','nature','shadow'):q.power[school]=0
        for k,v in p.items():
            if k in('speed','low','high'):q.bow[dict(low='min',high='max').get(k,k)]=v
            else:q[k]=v
        return q
    def watch(self,q,seed=3):return [(float(t),what,name,float(n),float(m)) for t,what,name,n,m in (x.split('|') for x in self.low.watch(q,seed).split('\n') if x)]
    def plain(self,rows,name):return [n for _,w,x,n,c in rows if w=='hit' and x==name and not c]
    def casts(self,q,n=60):return {k:v.casts for k,v in self.E.Run(q,n,5).abilities.items() if v.casts>0}
SURE=dict(spellHit=99,wandHit=99)

def warlock(vm):
    """What the game says of a Warlock and of his demons under level 60: sheets of the reference, then real fights (tools/below60/spells.py)."""
    x=Table(vm)
    # Lash of Pain, first rank: 16 points and .429 of the demon's spell damage, a tenth of its master's: 17.28 at 30 (EV-0079). At 126, with
    # Unholy Power, 37.4 beside a Demonic Knowledge that lends 30 at level 30 (EV-0077).
    for sp,talents,said in ((30,{},17.28),(126,dict(unholyPower=5,demonicKnowledge=3),37.42)):
        q=x.fight(30,talents,60,dict(demon='Succubus'),sp=sp,**SURE);q.unlearned=vm.table_from({7815:True})
        got=x.plain(x.watch(q),'Lash of Pain');assert got and all(abs(n-said)<.3 for n in got),(sp,got,said)
    # What a demon strikes for before its attack power, every two seconds: 12.05 a second for a Sayaad of level 20, 17.1 at level 30 (EV-0075), up
    # to 30.9 a blow for a Voidwalker of level 30, then halved (EV-0076). These sheets are of October: since then a swing keeps .83 of it and the
    # creatures that a demon is a share of strike a fifth harder, one for the other. 53 real Sayaads strike 1.02 times what these fights say.
    for level,demon,middle,most,part in ((20,'Succubus',24.1,29.3,1),(30,'Succubus',34.2,41.5,1),(30,'Voidwalker',24.4,30.9,.5)):
        blows=[]
        for seed in range(1,40):blows+=x.plain(x.watch(x.fight(level,{},60,dict(demon=demon),sp=0,spellCrit=-99),seed),'Demon Attack')
        G=vm.globals().DeltaSimGrowth;kept=G.armor(level)/(G.armor(level)+G.creature(level))*part;power=.83*(3*level+6)/7
        a,b=st.median(blows)/kept-power,max(blows)/kept-power
        assert abs(a/middle-1)<.04 and abs(b/most-1)<.02,(level,demon,a,b)
    # Real Imps leave 2.44 seconds between two bolts (17,000 of them), and the ticks of Bane of Agony grow by thirds.
    rows=x.watch(x.fight(25,{},60,sp=0,**SURE));bolts=[t for t,w,n,_,_ in rows if w=='hit' and n=='Firebolt']
    assert len(bolts)>15 and all(abs(b-a-2.44)<1e-6 for a,b in zip(bolts,bolts[1:])),bolts[:4]
    agony=x.plain(x.watch(x.fight(28,{},30,dict(noCorruption=True,noImmolate=True),sp=0,spellCrit=-99,**SURE)),'Bane of Agony')
    assert [round(n/14,2) for n in agony[:12]]==[.5]*4+[1]*4+[1.5]*4,agony
    # Corruption lasts twelve seconds, then fifteen, then eighteen.
    for level,count in ((13,4),(23,5),(33,6)):
        got=[t for t,w,n,_,_ in x.watch(x.fight(level,{},25,dict(noAgony=True,noImmolate=True),sp=0,**SURE)) if w=='hit' and n=='Corruption'];assert abs(got[count-1]-got[0]-3*(count-1))<1e-6 and (len(got)==count or got[count]-got[count-1]>3.1),(level,got)
    # Life Tap gives its points and the Spirit: 65 at level 16, one more for each level after it (docs/DEMONISTE.md).
    q=x.fight(42,{},120,dict(finishing=0),spirit=100,mp5=0,castingRegen=0);q.mana=300
    assert x.casts(q)['Life Tap']>3
    print('Lash of Pain, the blows of a demon, the pace of an Imp, Bane of Agony, Corruption: as in the game')
    # ---- the beta: what the talents change, what a real fight shows, the demon beside him
    main=lambda q:{k for k,v in x.casts(q).items() if v>.4}
    assert main(x.fight(25,{},20))=={'Bane of Agony','Corruption','Immolate','Shadow Bolt','Shoot','Firebolt'},main(x.fight(25,{},20))
    for level in (36,45):assert main(x.fight(level,dict(wrack=1,siphonLife=1),20))=={'Bane of Agony','Corruption','Siphon Life','Wrack','Firebolt'},main(x.fight(level,dict(wrack=1,siphonLife=1),20))
    assert {'Searing Pain'}<=main(x.fight(35,dict(demonicBrand=3),20)) and 'Shadow Bolt' not in main(x.fight(35,dict(demonicBrand=3),20))
    assert {'Conflagrate','Shadowburn'}<=main(x.fight(35,dict(conflagrate=1,shadowburn=1),20))
    assert [x.fight(l,t,20).options.finishing for l,t in ((12,{}),(39,{}),(40,{}),(50,{}),(36,dict(wrack=1)),(25,dict(demonicBrand=1)))]==[5,5,0,0,0,0] and x.fight(30,{},20,wand=None).options.finishing==0
    D=vm.globals().DeltaSimClasses.active.combat;q=x.fight(30,{},20);D.played(q,vm.table_from({5019:8,6223:2,6217:2,1106:9}),2)
    assert abs(q.options.finishing-4*q.bow.speed/q.castSpeed)<1e-9 and q.options.noImmolate and not q.options.noAgony and not q.options.noCorruption and main(q)=={'Bane of Agony','Corruption','Shadow Bolt','Shoot','Firebolt'},main(q)
    S=vm.globals().DeltaSim;said=[]
    vm.execute('beside=nil;UnitGUID=function(unit) return unit=="pet" and beside or nil end')
    for guid in (None,'Pet-0-4372-0-14-1860-0A04B7A7EF',None,'Pet-0-4372-0-14-1863-0A04B7A7EF','Pet-0-4372-0-14-9999-0A04B7A7EF','Player-77-0BADF00D'):
        vm.globals().beside=guid;S.version=(S.version or 0)+1;said.append(x.fight(30,{},20).demon)
    assert said==['Imp','Voidwalker','Voidwalker','Succubus','Succubus','Succubus'],said
    assert x.fight(30,{},20,dict(demon='Imp')).demon=='Imp'
    vm.globals().beside='Pet-0-4372-0-14-416-0A04B7A7EF';S.version=S.version+1;assert x.fight(30,{},20).demon=='Imp' # the next checks want him
    print('The spells of his talents, the share of the wand, what a real fight shows, the demon beside him: as asked')
def priest(vm):
    """What the game says of a Shadow Priest under level 60: sheets of the reference, then real fights (tools/below60/spells.py)."""
    x=Table(vm)
    # Each tick of Mind Flay is .18 or .35 stronger than the one before: 1, 1.35 and 1.82 in 10,500 of them.
    for rank,ramp in ((0,1),(1,1.18),(2,1.35)):
        got=x.plain(x.watch(x.fight(30,dict(mindFlay=1,improvedMindFlay=rank),30,dict(finishing=0,noPain=True,noBlast=True),sp=0,spellCrit=-99,mana=1e5,**SURE)),'Mind Flay')
        assert len(got)>=9 and all(abs(got[j+k]/got[j]-ramp**k)<1e-6 for j in range(0,9,3) for k in (1,2)),(rank,got[:6])
    # Shadow Word: Pain keeps its six ticks from its first rank, two more with its talent. The wand of a specialist: a quarter more, and Darkness and
    # Shadowform for one that shoots shadow.
    for talents,count in (({},6),(dict(improvedShadowWordPain=2),8)):
        got=[t for t,w,n,_,_ in x.watch(x.fight(14,talents,40,dict(finishing=0,noBlast=True),sp=0,**SURE)) if w=='hit' and n=='Shadow Word: Pain'];assert abs(got[count-1]-got[0]-3*(count-1))<1e-6 and (len(got)==count or got[count]-got[count-1]>3.0),(talents,got)
    for talents,times in (({},1),(dict(wandSpecialization=1),1.13),(dict(wandSpecialization=2),1.25),(dict(wandSpecialization=2,darkness=5),1.25*1.1)):
        got={round(n,4) for _,w,n_,n,c in x.watch(x.fight(30,talents,30,dict(finishing=99),low=40,high=40,spellCrit=-99,**SURE)) if w=='hit' and n_=='Shoot'};assert got=={round(40*times,4)},(talents,got)
    # Smite hurts more a creature under Shadow Word: Pain, for who has Power in Light.
    plain=lambda **o:x.plain(x.watch(x.fight(19,dict(powerInLight=5),14,dict(finishing=0,noBlast=True,**o),sp=0,spellCrit=-99,mana=1e5,**SURE)),'Smite')
    assert 1.05<st.mean(plain())/st.mean(plain(noPain=True))<1.15,(plain(),plain(noPain=True))
    print('Mind Flay, Shadow Word: Pain, the wand and Smite: as in the game')
    main=lambda q:{k for k,v in x.casts(q).items() if v>.4}
    assert main(x.fight(15,{},20))=={'Shadow Word: Pain','Mind Blast','Smite','Shoot'},main(x.fight(15,{},20))
    assert main(x.fight(28,dict(mindFlay=1),20))=={'Shadow Word: Pain','Mind Blast','Mind Flay','Shoot'},main(x.fight(28,dict(mindFlay=1),20))
    deep=dict(mindFlay=1,devouringContagion=2,shadowform=1,vampiricEmbrace=1)
    for level in (36,45):assert main(x.fight(level,deep,20))=={'Shadow Word: Pain','Devouring Plague','Mind Blast','Mind Flay'},main(x.fight(level,deep,20))
    assert [x.fight(l,t,20).options.finishing for l,t in ((12,{}),(29,{}),(30,{}),(45,{}),(36,deep))]==[8,8,5,5,0] and x.fight(20,{},20,wand=None).options.finishing==0
    D=vm.globals().DeltaSimClasses.active.combat;q=x.fight(36,deep,20);D.played(q,vm.table_from({5019:6,2767:2,8105:4,17312:7,15286:2,1309595:2}),2)
    assert abs(q.options.finishing-3*q.bow.speed/q.castSpeed)<1e-9 and main(q)=={'Shadow Word: Pain','Mind Blast','Mind Flay','Shadow Word: Death','Vampiric Embrace','Shoot'},main(q)
    # With Smite: three bolts of Penance a second apart, five ticks of Holy Fire, and Mind Flay never.
    light=lambda level,talents,seconds=20,**o:x.fight(level,talents,seconds,dict(o,style='smite'),sp=0,spellCrit=-99,**SURE)
    bolts=[t for t,w,n,_,_ in x.watch(light(32,dict(penance=1),finishing=0,noBlast=True,noPain=True,noFire=True)) if w=='hit' and n=='Penance']
    assert len(bolts)==6 and [round(b-a,3) for a,b in zip(bolts[:3],bolts[1:3])]==[1,1] and bolts[3]-bolts[0]>=12,bolts
    burn=[(t,n) for t,w,n,_,_ in x.watch(light(32,{},15,finishing=0,noBlast=True,noPain=True)) if w=='hit' and n.startswith('Holy Fire')]
    assert [n for _,n in burn]==['Holy Fire']+5*['Holy Fire burn'] and all(abs(b-a-2)<1e-6 for (a,_),(b,_) in zip(burn,burn[1:])),burn
    base={'Shadow Word: Pain','Mind Blast','Smite','Shoot'}
    for level,talents,more in ((12,{},set()),(20,{},{'Holy Fire'}),(25,dict(penance=1),{'Holy Fire','Penance'}),(32,dict(penance=1,mindFlay=1),{'Holy Fire','Penance'}),(45,dict(penance=1,devouringContagion=2),{'Holy Fire','Penance','Devouring Plague'})):
        q=light(level,talents);assert main(q)==base|more and q.options.finishing==(8 if level<30 else 5),(level,main(q))
    q=light(32,dict(penance=1));D.played(q,vm.table_from({591:9,585:0,8092:2,5019:4}),2);assert q.options.noFire and q.options.noPain and not q.options.noBlast and not q.options.penance,dict(q.options)
    print('The spells of his talents, in the Shadow and with Smite, the share of the wand, what a real fight shows: as asked')
def shaman(vm):
    """What the game says of an elemental Shaman under level 60: two logs of the reference (EV-0137), then real fights (tools/below60/spells.py)."""
    x=Table(vm);main=lambda q:{k for k,v in x.casts(q).items() if v>.4}
    # An overload does half of what its bolt does, and three ranks overload three bolts in ten: 273 of 894 there.
    q=x.fight(43,dict(lightningOverload=3),60,wand=None,sp=100,spellCrit=-99,mana=1e5,**SURE);got=x.E.Run(q,400,5).abilities
    bolt,over=got['Lightning Bolt'],got['Lightning Bolt overload'];assert abs(over.dmg/over.hits/(bolt.dmg/bolt.hits)-.5)<.01 and .27<over.hits/bolt.hits<.34,(over.dmg/over.hits,bolt.dmg/bolt.hits,over.hits/bolt.hits)
    # Flame Shock burns four times in twelve seconds. The shocks share six seconds, one less with Reverberation: Earth Shock never makes the
    # next Flame Shock wait.
    for talents,least in (({},6),(dict(reverberation=5),5)):
        rows=[(t,n) for t,w,n,_,_ in x.watch(x.fight(22,talents,60,wand=None,sp=0,mana=1e5,**SURE)) if w=='hit' and n in('Flame Shock','Earth Shock')]
        gaps_=[b[0]-a[0] for a,b in zip(rows,rows[1:])];flames=[t for t,n in rows if n=='Flame Shock'];assert min(gaps_)>=least-1e-6 and max(b-a for a,b in zip(flames,flames[1:]))<15,(talents,rows)
    burn=[t for t,w,n,_,_ in x.watch(x.fight(35,{},30,dict(noChain=True),wand=None,sp=0,**SURE)) if w=='hit' and n=='Flame Shock burn'];assert [round(b-a,3) for a,b in zip(burn[:4],burn[1:4])]==[3,3,3] and burn[4]-burn[3]>3,burn
    print('Overloads, the ticks of Flame Shock, what the shocks share: as in the game')
    assert main(x.fight(3,{},20,wand=None))=={'Lightning Bolt'} and main(x.fight(8,{},20,wand=None))=={'Lightning Bolt','Earth Shock'}
    for level in (12,20,29):assert main(x.fight(level,{},20,wand=None))=={'Lightning Bolt','Earth Shock','Flame Shock','Searing Totem'},main(x.fight(level,{},20,wand=None))
    assert main(x.fight(30,{},20,wand=None))=={'Lightning Bolt','Flame Shock'} and main(x.fight(45,dict(lightningOverload=3,elementalFocus=1),20,wand=None))=={'Lightning Bolt','Flame Shock','Chain Lightning'}
    D=vm.globals().DeltaSimClasses.active.combat;q=x.fight(24,{},20,wand=None);D.played(q,vm.table_from({943:9,8052:2}),2)
    assert main(q)=={'Lightning Bolt','Flame Shock'},main(q)
    print('The spells of his level, what a real fight shows: as asked')
def druid(vm):
    """What the game says of a balance Druid under level 60: real fights (tools/below60/spells.py)."""
    x=Table(vm);main=lambda q:{k for k,v in x.casts(q).items() if v>.4}
    # Moonfire burns three times at its first rank, then four, every three seconds; Insect Swarm six times, every two. Nature's Splendor
    # gives one more to each.
    for level,talents,name,every,count in ((5,{},'Moonfire burn',3,3),(12,{},'Moonfire burn',3,4),(12,dict(naturesSplendor=1),'Moonfire burn',3,5),(25,dict(insectSwarm=1),'Insect Swarm burn',2,6),(25,dict(insectSwarm=1,naturesSplendor=1),'Insect Swarm burn',2,7)):
        q=x.fight(level,talents,20,wand=None,sp=0,mana=1e5,**SURE);got=[t for t,w,n,_,_ in x.watch(q) if w=='hit' and n==name]
        assert len(got)>=count and all(abs(b-a-every)<1e-6 for a,b in zip(got[:count],got[1:count])) and (len(got)==count or level==5 or got[count]-got[count-1]>every+.05),(level,talents,got)
    print('The ticks of Moonfire and of Insect Swarm: as in the game')
    whole=dict(starlightWrath=5,insectSwarm=1,eclipse=3,naturesGrace=1);assert main(x.fight(3,{},20,wand=None))=={'Wrath'} and main(x.fight(19,{},20,wand=None))=={'Wrath','Moonfire'}
    assert main(x.fight(20,dict(starlightWrath=5),20,wand=None))=={'Starfire','Moonfire'}
    for level in (35,50):
        q=x.fight(level,whole,20,wand=None);assert main(q)=={'Starfire','Wrath','Moonfire','Insect Swarm'} and x.casts(q)['Starfire']>=x.casts(q)['Wrath']>2,x.casts(q)
    D=vm.globals().DeltaSimClasses.active.combat;q=x.fight(24,dict(insectSwarm=1),20,wand=None);D.played(q,vm.table_from({5179:14,8925:2,8926:1}),2)
    assert main(q)=={'Wrath','Moonfire'},main(q)
    print('The spells of his level, what a real fight shows: as asked')
OWN=dict(WARLOCK=(warlock,13),PRIEST=(priest,6),SHAMAN=(shaman,7),DRUID=(druid,4))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--zip');ap.add_argument('--class',dest='token',choices=CLASSES,required=True);ap.add_argument('--detail',action='store_true');ap.add_argument('--jit',type=int)
    a=ap.parse_args()
    if a.jit:gaps(load(a.token,True),a.token,a.jit,True);sys.exit()
    vm=load(a.token);own,least=OWN[a.token]
    ranks(vm,least);own(vm);low_mage.statistics(vm,refs(a.token));low_mage.storm(vm);gaps(vm,a.token,1000,a.detail)
    print('low_casters %s OK'%a.token)
