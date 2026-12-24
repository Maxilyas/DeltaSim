"""The Paladin at every level (docs/AVANT-60.md): the same fights as WoWSims, no error at any level, the numbers of the game.

    python tests/low_paladin.py             every check, under a minute
    python tests/low_paladin.py --detail    each fight, then each technique, beside the reference
    python tests/low_paladin.py --jit 60000 as many fights as the reference played, with LuaJIT

tests/low_paladin_refs.json holds the fights of a copy of WoWSims that accepts another level (tools/below60/paladin.py makes them again):
sixty thousand for each character. What this suite holds:

1. Level 60 is untouched: a sheet that says b.at=60 gives the fights of one that says nothing, digit for digit. tests/engine.py keeps
   the prints of those.
2. The gap to WoWSims, character by character, level by level and technique by technique. At level 60, what the published builds never
   show: a tree without the five points of Champion of the Light, a Dwarf against a beast, a pull without the Judgement of the Crusader.
3. From level 1 to 59 no talents, no hands, no missing rank and no creature ever break a fight, and a fight is the same twice.
4. The spells: the last rank that a level learns, or the one before when the client does not know it, nothing when there is none.
5. What was measured in the game under level 60 (docs/evidence of WoWSims, tools/below60/evidence.json), played by the engine.
6. The Hunter shares these files and does not fight under level 60 yet: he says so."""
import argparse,json,math,statistics as st,sys
from pathlib import Path
import modules
REFS=Path('tests/low_paladin_refs.json')
OWN={'Main Hand','Seal of Righteousness','Judgement of Righteousness','Seal of Command','Judgement of Command','Holy Strike','Consecration','Exorcism','Hammer of Wrath','Holy Shock'} # the rest: 'effect'
LUA=r'''
local M,C,E,db=DeltaSimProfiles,DeltaSimCharacter,DeltaSimEngine,DeltaSimCatalog
low={}
-- The sheet of a recorded fight and its settings.
function low.sheet(level,race,talents,at)
 return {gear={},ench={},suffix={},talents=C.ParseTalentString(talents) or {},buffs={},consumes={},stones={},poisons={},options={pet="PetNone",style="unsealed_wrath"},race=race,level=level,at=at,warnings={},name="low"}
end
function low.settings(seconds,spread,level,armor)
 return {duration=seconds,durationVariation=spread,rates={},target={level=level,armor=armor}}
end
function low.play(b,d,n,seed)
 local p=M.build(b,d)
 if p.error then return p.error end
 local r=E.Run(p,n,seed)
 local out={}
 for name,a in pairs(r.abilities) do out[#out+1]=string.format("%s|%.17g",name,a.dps) end
 return r.dps,r.stdev,table.concat(out,";")
end
function low.print(b,d,n,seed)
 local r=E.Run(M.build(b,d),n,seed)
 local out={}
 for i=1,#r.samples do out[i]=string.format("%.17g",r.samples[i]) end
 local names={}
 for name,a in pairs(r.abilities) do names[#names+1]=string.format("%s %.17g %.17g",name,a.dmg,a.casts) end
 table.sort(names)
 return table.concat(out," ").."|"..table.concat(names,"|")
end
-- ---- any character of a level
local seed=1
local function u() seed=seed*16807%2147483647;return seed/2147483647 end
local function pick(t) return t[math.floor(u()*#t)+1] end
local talents={}
for _,tree in ipairs(DeltaSimData.talentTrees) do for _,q in ipairs(tree.talents) do talents[#talents+1]={q.key,q.max} end end
local function build(level)
 local t,left,tries={},math.max(0,level-9),0
 while left>0 and tries<3000 do
  tries=tries+1
  local q=pick(talents)
  local had=t[q[1]] or 0
  if had<q[2] then
   t[q[1]]=had+1
   if M.validTalents(t) then left=left-1 else t[q[1]]=had>0 and had or nil end
  end
 end
 return t
end
local arms={}
local function armory(level)
 if arms[level] then return arms[level] end
 local a={two={},one={},off={},worn={}}
 for id,i in pairs(db.items) do
  local at=DeltaSimLevels[id] or 60
  if at<=level and at>=level-15 then
   if M.fits(i,16) and i.speed and i.low then local l=i.hand==4 and a.two or a.one;l[#l+1]=id
   elseif M.fits(i,17) then a.off[#a.off+1]=id
   else for _,slot in ipairs({1,2,3,5,6,7,8,9,10,11,13,15,18}) do if M.fits(i,slot) then a.worn[slot]=a.worn[slot] or {};table.insert(a.worn[slot],id);break end end end
  end
 end
 for _,l in ipairs({a.two,a.one,a.off}) do table.sort(l) end
 for _,l in pairs(a.worn) do table.sort(l) end
 arms[level]=a;return a
end
function low.any(level,k)
 seed=(level*104729+k*1299709+7919)%2147483647
 for _=1,3 do u() end
 local b=low.sheet(level,pick({"Human","Dwarf","Human","Dwarf","Undead","Troll","Tauren","Orc","HighOrderSkyborne","WindshaperSkyborne"}),"",level)
 local a=armory(level)
 b.talents=build(level)
 for _,slot in ipairs(M.slots) do if a.worn[slot] and u()<.6 then b.gear[slot]=pick(a.worn[slot]) end end
 local hands=u()
 if hands<.5 and #a.two>0 then b.gear[16]=pick(a.two)
 elseif #a.one>0 then b.gear[16]=pick(a.one);if u()<.7 and #a.off>0 then b.gear[17]=pick(a.off) end end
 if hands>.97 then b.gear[16],b.gear[17]=nil,nil end
 b.options.style=u()<.4 and "holy_shock" or "unsealed_wrath"
 for _,o in ipairs({"noCrusader","noConsecration","noHammer","noShock"}) do if u()<.3 then b.options[o]=true end end
 if u()<.2 then b.options.seal=pick({"righteous","command"}) end
 if u()<.4 then b.lack={[16]=math.floor(u()*5*level),[17]=math.floor(u()*5*level)} end
 if u()<.4 then
  b.unlearned={[DeltaSimPaladinRanks.born]=u()<.3 or nil,[20271]=u()<.3 or nil}
  for _,ranks in pairs(DeltaSimPaladinRanks) do if type(ranks)=="table" and ranks[1] then for _,r in ipairs(ranks) do if u()<.4 then b.unlearned[r[1]]=true end end end end
 end
 local to=math.max(1,math.min(63,level+math.floor(u()*9)-5))
 local d=low.settings(3+u()*40,u()*3,to,DeltaSimGrowth.creature(to))
 d.target.mob,d.target.count,d.target.front=math.floor(u()*11),pick({1,1,2,3,5,8}),u()<.7 or nil
 return b,d
end
function low.storm(level,k)
 local b,d=low.any(level,k)
 local p=M.build(b,d)
 if p.error then return p.error end
 local r,again=E.Run(p,3,k),E.Run(M.build(b,d),3,k)
 assert(r.dps==r.dps and r.dps>=0 and r.dps<1e5,"a strange number")
 for i=1,3 do assert(r.samples[i]==again.samples[i],"not the same twice") end
 return r.dps
end
-- ---- what he knows
function low.spells(level,missing)
 local out,p={},{level=level,unlearned=missing,baseMana=1000}
 for word,k in pairs(DeltaSimClasses.active.combat.known(p)) do if type(k)=="table" then out[#out+1]=word..":"..k.spell end end
 table.sort(out);return table.concat(out," ")
end
-- ---- a blow at a time: LOG holds t|name|dealt|critical|mana
function low.watch(p,fights,seed)
 local log={}
 E.trace={spend=function(t,mana) log[#log+1]=string.format("%.6f|spend|%.6f|0|0",t,mana) end,
  landed=function(t,name,mode,dealt,critical,f) if dealt and dealt>0 then log[#log+1]=string.format("%.6f|%s|%.9g|%d|%.9g",t,name,dealt,critical and 1 or 0,f.mana) end end}
 local ok,why=pcall(E.Run,p,fights,seed)
 E.trace=nil
 assert(ok,why)
 return table.concat(log,"\n")
end
'''
def load(jit=False):
    if jit:
        import lupa.luajit21 as J
        keep=modules.LuaRuntime;modules.LuaRuntime=J.LuaRuntime
        try:vm=modules.load('PALADIN')
        finally:modules.LuaRuntime=keep
    else:vm=modules.load('PALADIN')
    vm.execute('DeltaSimArmory.extend()');vm.execute(LUA,name='tests/low_paladin.py')
    return vm
def sheet(vm,r):
    """The character of a recorded fight and its settings, as the engine takes them."""
    low=vm.globals().low
    b=low.sheet(r['level'],r['race'],r['talents'],r['level'])
    for slot,id,suffix in r['gear']:
        b.gear[slot]=id
        if suffix:b.suffix[slot]=suffix
    for k,v in r['options'].items():b.options[k]=v
    if r.get('lack'):b.lack=vm.table_from({16:r['lack']})
    d=low.settings(r['seconds'],r['spread'],r['foe'],vm.globals().DeltaSimGrowth.creature(r['foe']))
    d.target.front=r['front'] or None
    # The creature of those fights has the shield of a raid boss, and never strikes him (tools/below60/paladin.py).
    if r['front']:d.target.block,d.target.strikes=int(54*r['foe']/63+.5),False
    if r.get('mob'):d.target.mob=r['mob']
    if r.get('count'):d.target.count=r['count']
    return b,d

def gaps(vm,n,detail=False):
    data=json.loads(REFS.read_text(encoding='utf-8'));rows=data['rows'];low=vm.globals().low
    by,parts,worst=dict(),dict(),0
    for j,r in enumerate(rows):
        b,d=sheet(vm,r);got=low.play(b,d,n,(j+1)*max(n,1000))
        assert not isinstance(got,str),(r['kind'],r['level'],got)
        dps,sd,names=got;mine={}
        for name,v in (x.split('|') for x in names.split(';')):
            name=name if name in OWN else 'effect';mine[name]=mine.get(name,0)+float(v)
        gap=100*(dps/r['dps']-1);chance=100*math.hypot(sd/n**.5,r['sd']/data['fights']**.5)/r['dps']
        if detail:
            print('%-12s level %d against %d, %d s, %s x%d  WoWSims %7.2f  here %7.2f  %+.2f %% (chance %.2f)'%(r['kind'],r['level'],r['foe'],r['seconds'],'face' if r['front'] else 'back',r.get('count') or 1,r['dps'],dps,gap,chance))
        # A fight and a half per cent apart at most, chance taken away.
        assert abs(gap)<1.5+3*chance,(r['kind'],r['level'],r['foe'],'WoWSims',r['dps'],'here',dps,'gap',gap,'chance',chance)
        by.setdefault(('level',r['level']),[]).append((gap,chance));by.setdefault(('kind',r['kind']),[]).append((gap,chance));by.setdefault(('all',''),[]).append((gap,chance))
        for name in set(r['by'])|set(mine):
            q=parts.setdefault(name,[0,0]);q[0]+=(mine.get(name,0)-r['by'].get(name,0))/r['dps'];q[1]+=r['by'].get(name,0)/r['dps']
    for (what,key),l in sorted(by.items(),key=lambda q:(q[0][0]=='all',q[0][0],str(q[0][1]))):
        mean=st.mean(g for g,_ in l);chance=math.hypot(*(c for _,c in l))/len(l)
        if detail or what=='all':print('%s %s: %d characters, %+.2f %% (chance %.2f), %.2f %% apart on average, %.2f %% at most'%(what,key,len(l),mean,chance,st.mean(abs(g) for g,_ in l),max(abs(g) for g,_ in l)))
        # The mean of a group: half a per cent, chance taken away.
        assert abs(mean)<.5+3*chance,(what,key,mean,chance)
    for name,(off,share) in sorted(parts.items(),key=lambda q:-q[1][1]):
        off,share=100*off/len(rows),100*share/len(rows)
        if detail:print('  %-28s %5.1f %% of the damage, %+.2f points apart'%(name,share,off))
        assert abs(off)<.25,(name,'points of the whole',off)
    print('%d fights from level %d to level %d beside WoWSims, %d here for each: OK'%(len(rows),min(r['level'] for r in rows),max(r['level'] for r in rows),n))

def untouched(vm):
    """b.at=60, no missing point and no missing rank, or none of the three words: the same digits."""
    vm.execute(r'''function low.sixty(k)
 local M=DeltaSimProfiles
 local b,d=low.any(60,k)
 b.lack,b.unlearned,b.at,d.target.front=nil,nil,nil,nil
 if DeltaSimPresets[k] then b=M.preset(k,k%2==0,"Human") end
 if M.build(b,d).error then return 0 end
 local plain=low.print(b,d,3,k)
 b.at=60;assert(low.print(b,d,3,k)==plain,"b.at=60 changes a fight of level 60")
 b.lack,b.unlearned={},{};assert(low.print(b,d,3,k)==plain,"an empty list changes a fight of level 60")
 d.target.front=false;assert(low.print(b,d,3,k)==plain,"behind is not the default")
 d.target.front=true
 return low.print(b,d,3,k)==plain and 1 or 2
end''')
    seen=[vm.globals().low.sixty(k) for k in range(1,41)];count=len(seen)-seen.count(0)
    assert count>30 and seen.count(2)>.8*count,seen # in front, almost every fight changes
    print('Level 60, %d characters: the same digits with b.at, b.lack and b.unlearned that say nothing'%count)

def storm(vm,each=16):
    said,fought=set(),0
    for level in range(1,60):
        for k in range(1,each+1):
            got=vm.globals().low.storm(level,k)
            if isinstance(got,str):said.add(got)
            else:fought+=1
    assert fought>.85*59*each and len(said)<=1,(fought,said) # a hand without a weapon says so
    print('%d characters of any talents, levels 1 to 59: no error, the same fights twice'%fought)

def ranks(vm):
    g=vm.globals();table={w:[tuple(q.values()) for q in v.values()] for w,v in g.DeltaSimPaladinRanks.items() if w not in ('born','judgement','favor')}
    assert set(table)=={'righteous','command','crusader','strike','ground','exorcism','hammer','shock'}
    for level in range(1,61):
        want=' '.join(sorted('%s:%d'%(w,[q[0] for q in l if q[1]<=level][-1]) for w,l in table.items() if any(q[1]<=level for q in l)))
        assert g.low.spells(level)==want,(level,g.low.spells(level),want)
    # The last rank of each one is not learned: the one before. None is: nothing, but for the seal that everybody is born with.
    last={l[-1][0]:True for l in table.values()}
    want=' '.join(sorted('%s:%d'%(w,l[-2][0]) for w,l in table.items()))
    assert g.low.spells(60,vm.table_from(last))==want
    every={q[0]:True for l in table.values() for q in l}
    assert g.low.spells(60,vm.table_from(every))=='righteous:21084'
    assert g.low.spells(60,vm.table_from({**every,20154:True}))==''
    # What the tooltips say at level 60 (tests/paladin_vindicte.py), and two of the game at level 20, 2 to 4 and 5 to 7 (EV-0101).
    q={w:l[-1] for w,l in table.items()}
    assert q['strike'][4:6]==(81,24) and q['strike'][7]==50 and q['ground'][4:6]==(39,12) and q['shock'][4:6]==(334,28)
    for id,low,high in ((679,2,4),(1866,5,7)):
        _,learned,_,till,a,width,gain,share=[q for q in table['strike'] if q[0]==id][0];more=(min(20,till)-learned)*gain
        assert (math.floor((a+more)*share/100),math.ceil((a+more+width)*share/100))==(low,high),id
    print('Ranks: the last one of each level, the one before when it is not learned')

def measured(vm):
    """The numbers of the game under level 60 that these fights can give again."""
    g=vm.globals();low=g.low;M=g.DeltaSimProfiles
    def fight(level,seconds=60,talents=None,missing=(),**p):
        b=low.sheet(level,'Human','',level);b.gear[16]=6214 # any two-handed weapon: its numbers come next
        b.options.noCrusader=p.pop('noCrusader',True);b.options.noConsecration=p.pop('noConsecration',True)
        if missing:b.unlearned=vm.table_from({i:True for i in missing})
        q=M.build(b,low.settings(seconds,0,level,g.DeltaSimGrowth.creature(level)))
        assert not q.error,q.error
        q.sp,q.holy=0,0
        for k,v in (talents or {}).items():q.talents[k]=v
        for k,v in p.items():
            if k in('speed','two'):q.mh[k]=v
            else:q[k]=v
        return q
    def watch(q,fights=6,seed=3):return [(float(t),n,float(d),c=='1',float(m)) for t,n,d,c,m in (x.split('|') for x in low.watch(q,fights,seed).split('\n'))]
    seals=[q[1] for q in g.DeltaSimPaladinRanks.righteous.items()]
    ladder=[tuple(q.values())[0] for q in seals];off=[]
    # Seal of Righteousness, fifty-one numbers from level 13 to level 48, four ranks and the two hands (EV-0059).
    for r in (r for r in json.loads(Path('tools/below60/evidence.json').read_text(encoding='utf-8'))['rows'] if r['kind']=='seal'):
        q=fight(r['level'],12,dict(improvedSeals=r['seals']),ladder[r['rank']:],speed=r['speed'],two=r['two'],sp=r['sp'])
        hit=[d for _,n,d,c,_ in watch(q,2) if n=='Seal of Righteousness' and not c][0]
        if r.get('seen'):assert min(r['seen'])-.5<hit<max(r['seen'])+.5,(r,hit)
        else:assert abs(hit/r['mean']-1)<.03,(r,hit);off.append(abs(hit/r['mean']-1))
    print('Seal of Righteousness in the game, 51 numbers: %.2f %% apart on average, %.2f %% at most'%(100*st.mean(off),100*max(off)))
    # Spirit, 37 and 36 mana every five seconds at 30 and 29 (EV-0253): the seal is paid before the fight, then nothing is.
    for spirit,said in ((30,37),(29,36)):
        rows=[(t,m) for t,n,_,_,m in watch(fight(14,12,None,(20271,678,679),speed=1.5,spirit=spirit,mp5=0,mana=500),1) if 5.2<t and m<499.9]
        rate=(rows[-1][1]-rows[0][1])/(rows[-1][0]-rows[0][0])*5
        assert len(rows)>1 and math.floor(rate+.3)==said and abs(rate-1.25*spirit)<.8,(spirit,rate)
    # Consecrated Ground 2/2 at level 30: a tenth more under the mark, that outlasts the last tick by six tenths of a second (EV-0015).
    q=fight(30,60,dict(consecratedGround=2),noConsecration=False,mana=1e5)
    rows=watch(q);hits=sorted({round(d,3) for _,n,d,c,_ in rows if n=='Seal of Righteousness' and not c})
    assert len(hits)==2 and abs(hits[1]/hits[0]-1.10)<1e-3,hits
    # A tick under the Judgement of the Crusader: 0.041 a point in the game, with Vengeance or without (EV-0143).
    power=[tuple(x.values()) for x in g.DeltaSimPaladinRanks.crusader.values()];power=[x[4] for x in power if x[1]<=30][-1]
    for points in (0,3):
        a,b=(watch(fight(30,40,dict(vengeance=points),noConsecration=False,noCrusader=plain,mana=1e5),4) for plain in (False,True))
        # The same tick, without what Vengeance gives to the rest of it: the least of each.
        k=(min(d for _,n,d,c,_ in a if n=='Consecration' and not c)-min(d for _,n,d,c,_ in b if n=='Consecration' and not c))/power
        assert abs(k-.041)<.002,(points,k)
    # Seal of Command: 27 spell power give 5.5 to a blow, 20.4 % (EV-0061).
    a,b=([d for _,n,d,c,_ in watch(fight(25,40,dict(sealOfCommand=1),sp=sp)) if n=='Seal of Command' and not c] for sp in (27,0))
    assert len(a)==len(b)>10 and abs(st.mean(x-y for x,y in zip(a,b))-5.52)<.06,st.mean(x-y for x,y in zip(a,b))
    # Sanctified Judgement gives back 20, 40 or 60 % of what the seal cost, Benediction taken off (EV-0063).
    for points,benediction in ((3,5),(3,2)):
        q=fight(20,30,dict(sanctifiedJudgement=points,benediction=benediction),spirit=0,mp5=0,mana=1e4)
        rows=watch(q,1);end=[m for _,n,_,_,m in rows if n!='spend'][-1];paid=[(t,d) for t,n,d,_,_ in rows if n=='spend']
        last=[t for t,n,_,_,_ in rows if n!='spend'][-1];seal=60*(1-.02*benediction) # the third rank of Seal of Righteousness
        judged=sum(abs(d-round(.06*q.baseMana)*(1-.02*benediction))<1e-6 for t,d in paid if t<last)
        back=end-1e4+sum(d for t,d in paid if t<last)
        assert judged>1 and abs(back/judged/seal-.2*points)<.01,(points,benediction,back,judged,seal)
    print('Spirit, Consecrated Ground, the Crusader under Vengeance, Seal of Command and Sanctified Judgement: as in the game')

def faced(vm):
    """What real fights say of a creature in front of him. It blocks for one point: 456 blocks of 456, from level 13 to level 57. It
    strikes back every two seconds: what he parries brings his next swing sooner, by .24 of a swing on average."""
    g=vm.globals();low=g.low
    def fight(speed,points=0,**target):
        b=low.sheet(40,'Human','',40);b.gear[16]=6214;b.options.noCrusader=b.options.noConsecration=True
        q=g.DeltaSimProfiles.build(b,low.settings(60,5,40,g.DeltaSimGrowth.creature(40)));assert not q.error,q.error
        q.mh.speed=speed;q.talents.deflection=points;q.target.front=True
        for k,v in target.items():q.target[k]=v
        return q
    def swings(q,n=40):return [float(d) for t,name,d,c,m in (x.split('|') for x in low.watch(q,n,5).split('\n')) if name=='Main Hand']
    a,b=swings(fight(3.5,block=34)),swings(fight(3.5));assert len(a)==len(b)>500
    taken=[round(y-x,6) for x,y in zip(a,b) if y!=x];assert set(taken)=={34-1.},set(taken) # beside the shield of a raid boss, 54 at level 63
    assert .03<len(taken)/len(a)<.075,len(taken)/len(a)
    # Not a swing of two seconds: it would always meet the blows of the creature at the same point.
    for speed,points in ((3.5,0),(3.5,5),(2.7,5)):
        a,b=(len(swings(fight(speed,points,**more),240)) for more in ({'strikes':False},{}))
        more=.5*(.05+.01*points)*.24*speed;assert abs(b/a-1-more)<.008,(speed,points,b/a-1,more)
    print('A creature that blocks for one point, and whose blows he parries: his swings come sooner')
def hunter():
    vm=modules.load('HUNTER');g=vm.globals()
    vm.execute('b=DeltaSimProfiles.preset(1,true,"Human");b.at=40;b.level=40;why=DeltaSimProfiles.build(b,{duration=20,durationVariation=0,rates={},target={level=40,armor=2262}}).error')
    assert g.why==g.DeltaSim.text('error.level'),g.why
    print('Hunter below level 60: %s'%g.why)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--zip');ap.add_argument('--detail',action='store_true');ap.add_argument('--jit',type=int)
    a=ap.parse_args()
    if a.jit:gaps(load(True),a.jit,True);sys.exit()
    vm=load()
    ranks(vm);measured(vm);faced(vm);untouched(vm);storm(vm);hunter();gaps(vm,1200,a.detail)
    print('low_paladin OK')
