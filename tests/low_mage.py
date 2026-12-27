"""The Mage at every level (docs/AVANT-60.md): the same fights as WoWSims, no error at any level, the numbers of the game.

    python tests/low_mage.py             every check, under a minute
    python tests/low_mage.py --detail    each fight, then each technique, beside the reference
    python tests/low_mage.py --jit 60000 as many fights as the reference played, with LuaJIT

tests/low_mage_refs.json holds the fights of a copy of WoWSims that accepts another level (tools/below60/mage.py makes them again).
What this suite holds:

1. Level 60 is untouched, for the five classes that cast: a sheet that says b.at=60 gives the fights of one that says nothing, digit for
   digit. tests/engine.py keeps the prints of those. The four others share these files (tests/low_casters.py).
2. The gap to WoWSims, character by character, level by level and technique by technique, and every statistic of the sheets.
3. From level 1 to 59 no talents, no wand, no missing rank and no creature ever break a fight, and a fight is the same twice.
4. The spells: the last rank that a level learns, or the one before when the client does not know it, nothing when there is none. The last
   rank of level 60 is the row that Casters.lua holds by hand.
5. What was measured in the game under level 60, played by the engine: sheets of the reference (docs/evidence), then what the public
   reports of December 2026 say (tools/below60/spells.py).
6. The beta around him (DeltaSim/Beta.lua): the list follows the role of the page, a real fight says how long the wand was in his hand."""
import argparse,json,math,statistics as st,sys
from pathlib import Path
import modules
REFS=Path('tests/low_mage_refs.json')
LUA=r'''
local M,C,E,db,D=DeltaSimProfiles,DeltaSimCharacter,DeltaSimEngine,DeltaSimCatalog,DeltaSimClasses.active.combat
low={}
-- The sheet of a recorded fight and its settings.
function low.sheet(level,race,talents)
 return {gear={},ench={},suffix={},talents=C.ParseTalentString(talents) or {},buffs=M.copy(D.own or {}),consumes={},stones={},poisons={},options={},race=race,level=level,at=level,warnings={},name="low"}
end
function low.settings(seconds,spread,level)
 return {duration=seconds,durationVariation=spread,rates={},target={level=level,armor=DeltaSimGrowth.creature(level),front=true}}
end
function low.play(b,d,n,seed)
 local p=M.build(b,d)
 if p.error then return p.error end
 local r=E.Run(p,n,seed)
 local out={}
 for name,a in pairs(r.abilities) do
  local tries=a.hits+a.crits+a.miss
  if a.casts>0 or a.dmg>0 or tries>0 then out[#out+1]=string.format("%s|%.17g|%.17g|%.17g|%.17g|%.17g",name,a.dps,a.casts,a.hits+a.crits,a.crits,a.miss) end
 end
 return r.dps,r.stdev,table.concat(out,";")
end
-- What the reference is asked: the rank of each spell, by its word, the list, how long the wand ends the creature, is there one, the talents.
function low.ranks(b,d)
 local p=M.build(b,d)
 local out={}
 for word,row in pairs(D.known(p,DeltaSimCasters.class.spells)) do if row.id then out[#out+1]=word..":"..row.id end end
 local taken={}
 for word,n in pairs(p.talents) do if n>0 then taken[#taken+1]=word..":"..n end end
 return table.concat(out," "),p.options.style,p.options.finishing,p.bow~=nil,table.concat(taken," ")
end
function low.print(b,d,n,seed)
 local r=E.Run(M.build(b,d),n,seed)
 local out={}
 for i=1,#r.samples do out[i]=string.format("%.17g",r.samples[i]) end
 return table.concat(out," ")
end
-- Level 60, any class that casts: the published builds, then the same with the words of a lower level that say nothing.
function low.sixty(k)
 local b=M.preset(k,k%2==0,DeltaSimClasses.active.races and DeltaSimClasses.active.races[1] or "Human")
 local d={duration=40,durationVariation=5,rates={},target=M.copy(M.target)}
 if M.build(b,d).error then return 0 end
 local plain=low.print(b,d,3,k)
 b.at=60;assert(low.print(b,d,3,k)==plain,"b.at=60 changes a fight of level 60")
 b.lack,b.unlearned,b.role={},{},"none";assert(low.print(b,d,3,k)==plain,"an empty list changes a fight of level 60")
 b.at=40
 return M.build(b,d).error==DeltaSim.text("error.level") and 1 or 2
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
local worn={}
local function wardrobe(level)
 if worn[level] then return worn[level] end
 local a={}
 for id,i in pairs(db.items) do
  local at=DeltaSimLevels[id] or 60
  if at<=level and at>=level-15 then for _,slot in ipairs(M.slots) do if slot~=12 and slot~=14 and M.fits(i,slot) then a[slot]=a[slot] or {};table.insert(a[slot],id) end end end
 end
 for _,l in pairs(a) do table.sort(l) end
 worn[level]=a;return a
end
-- What a sheet of the class can say: its lists, the roles of its page, the spells that it does without (tests/low_casters.py for the others).
low.words={styles={"frost","fire","arcane","frostfire","arcaneFire","frostMana"},roles={"frost","fire","arcane"},flags={"noFireBlast","noCone","noLance","noBarrier","cooldowns"}}
function low.any(level,k)
 seed=(level*104729+k*1299709+7919)%2147483647
 for _=1,3 do u() end
 local b=low.sheet(level,pick(M.races),"")
 local a=wardrobe(level)
 b.talents=build(level)
 for _,slot in ipairs(M.slots) do
  local id=a[slot] and u()<.6 and pick(a[slot])
  if id and M.canEquip(b.gear,slot,id) then b.gear[slot]=id end
 end
 local o=b.options
 o.style=u()<.75 and pick(low.words.styles) or nil
 b.role=u()<.75 and pick(low.words.roles) or nil
 if u()<.5 then o.finishing=u()*25 end
 if u()<.5 then o.charges=math.floor(u()*5) end
 for _,key in ipairs(low.words.flags) do if u()<.2 then o[key]=true end end
 if u()<.4 then b.lack={[18]=math.floor(u()*5*level)} end
 if u()<.4 then
  b.unlearned={}
  for _,ranks in pairs(DeltaSimCasterRanks) do for _,r in ipairs(ranks) do if u()<.4 then b.unlearned[r[1]]=true end end end
 end
 local to=math.max(1,math.min(63,level+math.floor(u()*11)-5))
 local d=low.settings(1+u()*45,u()*3,to)
 d.target.mob,d.target.count,d.target.front=math.floor(u()*11),pick({1,1,2,3,5,8}),u()<.7 or nil
 return b,d
end
function low.storm(level,k)
 local b,d=low.any(level,k)
 local p=M.build(b,d)
 if p.error then return p.error end
 if k%4==0 then p.begins=u() end
 local r,again=E.Run(p,3,k),E.Run(p,3,k)
 assert(r.dps==r.dps and r.dps>=0 and r.dps<1e5,"a strange number")
 for i=1,3 do assert(r.samples[i]==again.samples[i],"not the same twice") end
 return r.dps
end
-- ---- what he knows: the spell of each word and its numbers, points at this level, share, mana
function low.known(level,missing,taken)
 local out={}
 for word,row in pairs(D.known({level=level,unlearned=missing,options={},talents=taken},DeltaSimCasters.class.spells)) do
  if type(row)=="table" and row.name or DeltaSimCasterRanks[word] then out[#out+1]=string.format("%s %s %.6g %.6g %s %.6g",word,tostring(row.id),(row.base or 0)+(row.gain or 0),row.coef or 0,tostring(row.cost or row.share and "share"..row.share),row.cast or 0) end
 end
 table.sort(out);return table.concat(out,"\n")
end
-- ---- one fight, event by event: t|what|name|amount|critical or mana
function low.watch(p,seed)
 local log={}
 E.trace={spend=function(t,n,mana) log[#log+1]=string.format("%.6f|spend||%.6f|%.6f",t,n,mana) end,cast=function(t,name) log[#log+1]=string.format("%.6f|cast|%s|0|0",t,name) end,
  landed=function(t,name,n,critical) log[#log+1]=string.format("%.6f|hit|%s|%.9g|%d",t,name,n,critical and 1 or 0) end}
 local ok,why=pcall(E.Run,p,1,seed or 3)
 E.trace=nil
 assert(ok,why)
 return table.concat(log,"\n")
end
function low.stats(b,d)
 local p=M.build(b,d)
 -- The sheet of the reference leaves out what a demon that is out gives to its master's spells (Demonic Knowledge); its fights count it.
 local q,lent=p.power,D.brings and D.brings(p).sp or 0
 return p.intellect,p.spirit,p.stamina,p.mana,p.sp-lent,q.arcane,q.fire,q.frost,q.nature,q.shadow,p.spellHit,p.spellCrit,p.castSpeed,p.mp5,p.maxHealth,p.pierce
end
'''
def load(jit=False,token='MAGE'):
    if jit:
        import lupa.luajit21 as J
        keep=modules.LuaRuntime;modules.LuaRuntime=J.LuaRuntime
        try:vm=modules.load(token)
        finally:modules.LuaRuntime=keep
    else:vm=modules.load(token)
    vm.execute('DeltaSimArmory.extend()');vm.execute(LUA,name='tests/low_mage.py')
    return vm
def sheet(vm,r):
    """The character of a recorded fight and its settings, as the engine takes them."""
    low=vm.globals().low
    b=low.sheet(r['level'],r['race'],r['talents'])
    for slot,id,suffix in r['gear']:
        b.gear[slot]=id
        if suffix:b.suffix[slot]=suffix
    for k,v in r['options'].items():b.options[k]=v
    if r.get('role'):b.role=r['role']
    if r.get('lack'):b.lack=vm.table_from({18:r['lack']})
    if r.get('missing'):b.unlearned=vm.table_from({i:True for i in r['missing']})
    d=low.settings(r['seconds'],r['spread'],r['foe'])
    if r.get('mob'):d.target.mob=r['mob']
    return b,d

def gaps(vm,n,detail=False,only=None,refs=REFS):
    data=json.loads(refs.read_text(encoding='utf-8'));rows=data['rows'];low=vm.globals().low
    by,parts=dict(),dict();wrong=0
    for j,r in enumerate(rows):
        if only and not only(r):continue
        b,d=sheet(vm,r);got=low.play(b,d,n,(j+1)*max(n,1000))
        assert not isinstance(got,str),(r['kind'],r['level'],got)
        dps,sd,names=got;mine={}
        for name,*v in (x.split('|') for x in names.split(';')):
            v=list(map(float,v));name=name.replace(' burn','')
            q=mine.setdefault(name,[0.]*5);mine[name]=[a+c for a,c in zip(q,v)]
        gap=100*(dps/r['dps']-1);chance=100*math.hypot(sd/n**.5,r['sd']/r['n']**.5)/r['dps']
        if detail:
            print('%3d %-10s level %d against %d, %d s %-6s  WoWSims %7.2f  here %7.2f  %+.2f %% (chance %.2f)'%(j,r['kind'],r['level'],r['foe'],r['seconds'],r['tree'],r['dps'],dps,gap,chance))
            if abs(gap)>.4+3*chance or detail=='all':
                for name in sorted(set(r['by'])|set(mine),key=lambda k:-max(r['by'].get(k,[0])[0],mine.get(k,[0])[0])):
                    print('       %-18s WoWSims %s\n       %-18s here    %s'%(name,' '.join('%s %.3f'%q for q in zip(('dps','casts','hits','crits','misses'),r['by'].get(name,[0]*5))),'',' '.join('%s %.3f'%q for q in zip(('dps','casts','hits','crits','misses'),mine.get(name,[0]*5)))))
        else:
            # A fight and a half per cent apart at most, chance taken away.
            assert abs(gap)<1.5+3*chance,(r['kind'],r['level'],r['foe'],'WoWSims',r['dps'],'here',dps,'gap',gap,'chance',chance)
        for k in (('level',r['level']),('kind',r['kind']),('tree',r['tree']),('all','')):by.setdefault(k,[]).append((gap,chance))
        for name in set(r['by'])|set(mine):
            q=parts.setdefault(name,[0,0]);q[0]+=(mine.get(name,[0])[0]-r['by'].get(name,[0])[0])/r['dps'];q[1]+=r['by'].get(name,[0])[0]/r['dps']
    count=len(by['all',''])
    for (what,key),l in sorted(by.items(),key=lambda q:(q[0][0]=='all',q[0][0],str(q[0][1]))):
        mean=st.mean(g for g,_ in l);chance=math.hypot(*(c for _,c in l))/len(l)
        if detail or what=='all':print('%s %s: %d characters, %+.2f %% (chance %.2f), %.2f %% apart on average, %.2f %% at most'%(what,key,len(l),mean,chance,st.mean(abs(g) for g,_ in l),max(abs(g) for g,_ in l)))
        if not detail:assert abs(mean)<.5+3*chance,(what,key,mean,chance)
    for name,(off,share) in sorted(parts.items(),key=lambda q:-q[1][1]):
        off,share=100*off/count,100*share/count
        if detail:print('  %-28s %5.1f %% of the damage, %+.2f points apart'%(name,share,off))
        else:assert abs(off)<.25,(name,'points of the whole',off)
    print('%d fights from level %d to level %d beside WoWSims, %d here for each: OK'%(count,min(r['level'] for r in rows),max(r['level'] for r in rows),n))
def statistics(vm,refs=REFS):
    """Every sheet of the references: Intellect, Spirit, Stamina, mana, spell damage, hit, critical strikes, speed, health, piercing."""
    n=0
    for r in json.loads(refs.read_text(encoding='utf-8'))['rows']:
        have=vm.globals().low.stats(*sheet(vm,r));want=r['stats'];n+=1
        if len(want)==14:want=want[:8]+list(have[8:10])+want[8:] # those of the Mage say nothing of nature and shadow
        # The reference rounds the sheet before Blood Pact comes, and again after: a point of Stamina at times, that no spell reads.
        if have[2]-want[2]==1 and 'bloodPact' in vm.globals().DeltaSimCasterRanks:want=want[:2]+[have[2]]+want[3:14]+[have[14]]+want[15:]
        assert all(abs(a-b)<1e-3*max(1,abs(b)) for a,b in zip(have,want)),(r['kind'],r['level'],r['race'],[(k,a,b) for k,(a,b) in enumerate(zip(have,want)) if abs(a-b)>=1e-3*max(1,abs(b))])
    print('Statistics: %d sheets as in WoWSims'%n)

def untouched(vm):
    """The five classes that cast: b.at=60, an empty list and a role change nothing at level 60."""
    count={}
    for token in ('MAGE','PRIEST','WARLOCK','SHAMAN','DRUID'):
        own=vm if token=='MAGE' else modules.load(token)
        if token!='MAGE':own.execute(LUA,name='tests/low_mage.py')
        seen=[own.globals().low.sixty(k) for k in range(1,1+len(own.globals().DeltaSimPresets))];count[token]=len(seen)-seen.count(0)
        # Who has the ranks of his spells fights below level 60; the others say that they do not.
        assert count[token] and seen.count(2 if own.globals().DeltaSimCasterRanks else 1)==count[token],(token,seen)
    print('Level 60: the same digits with b.at, b.lack, b.unlearned and b.role that say nothing,',', '.join('%s %d builds'%q for q in count.items()))
def storm(vm,each=16):
    said,fought=set(),0
    for level in range(1,60):
        for k in range(1,each+1):
            got=vm.globals().low.storm(level,k)
            if isinstance(got,str):said.add(got)
            else:fought+=1
    assert fought==59*each and not said,(fought,said)
    print('%d characters of any talents, levels 1 to 59, with a wand or without: no error, the same fights twice'%fought)
def ranks(vm):
    """The last rank of each level, the one before when it is not learned, nothing without any. At level 60 the numbers of Casters.lua."""
    g=vm.globals();table={w:[tuple(q.values()) for q in l.values()] for w,l in g.DeltaSimCasterRanks.items() if w!='wands'}
    def known(level,missing=()):return {q[0]:q[1:] for q in (r.split() for r in g.low.known(level,vm.table_from({i:True for i in missing})).split('\n') if r) if q[1]!='nil'}
    for level in range(1,60):
        got=known(level)
        assert {w:int(v[0]) for w,v in got.items() if w in table}=={w:[q[0] for q in l if q[1]<=level][-1] for w,l in table.items() if any(q[1]<=level for q in l)},level
    last=known(59,[l[-1][0] for l in table.values() if l[-1][1]<60])
    for w,l in table.items():
        rest=[q for q in l if q[1]<60];want=rest[-2][0] if l[-1][1]<60 and len(rest)>1 else rest[-1][0] if l[-1][1]==60 else None
        assert (int(last[w][0]) if w in last else None)==want,(w,last.get(w),want)
    assert not known(59,[q[0] for l in table.values() for q in l])
    # A talent teaches the first rank of its spell under the level of that rank, with its plain points; a rank below stays unknown without it.
    early=dict((q.split()[0],q.split()[1:]) for q in g.low.known(36,None,vm.table_from(dict(iceBarrier=1,pyroblast=1))).split('\n'))
    assert early['iceBarrier'][0]=='11426' and 'iceBarrier' not in known(36)
    early=dict((q.split()[0],q.split()[1:]) for q in g.low.known(16,None,vm.table_from(dict(pyroblast=1,iceLance=1))).split('\n'))
    assert (early['pyroblast'][0],float(early['pyroblast'][1]))==('11366',122) and early['iceLance'][0]=='1312002' and 'pyroblast' not in known(16)
    # The rows of level 60, written by hand, are the last ranks: the points of one level less, the share, the mana.
    top=known(59);rows=g.DeltaSimCasters['class'].spells;same=0
    fired=dict(arcaneMissiles='missile',blizzard='blizzardTick')
    for w,l in table.items():
        row=rows[fired.get(w,w)];q=l[-1]
        if not row or not row.base or len(q)<9:continue
        points,gain,share=(q[6],q[7],q[8]) if w in fired else (q[5],q[6],q[8]);grown=(min(60,q[3])-q[1])*gain
        assert abs(row.base+(row.gain or 0)-points-grown)<.01 and abs(row.coef-share)<1e-3,(w,row.base,row.gain,row.coef,q);same+=1
        if q[2]>0:assert (rows[w].cost or q[2])==q[2],(w,rows[w].cost,q[2])
    assert same>=11,same
    print('Ranks: the last one of each level, the one before when it is not learned; the %d rows of level 60 are the last ones'%same)
def measured(vm):
    """The numbers of the game under level 60 that these fights can give again."""
    g=vm.globals();low=g.low;M=g.DeltaSimProfiles
    def fight(level,talents={},seconds=40,options={},**p):
        b=low.sheet(level,'Orc','');b.gear[18]=5071 # any wand: its numbers come next
        b.loose=True
        for k,v in talents.items():b.talents[k]=v
        for k,v in options.items():b.options[k]=v
        q=M.build(b,low.settings(seconds,0,level));assert not q.error,q.error
        for school in ('arcane','fire','frost'):q.power[school]=0
        for k,v in p.items():
            if k in('speed','low','high'):q.bow[dict(low='min',high='max').get(k,k)]=v
            else:q[k]=v
        return q
    def watch(q,seed=3):return [(float(t),what,name,float(n),float(m)) for t,what,name,n,m in (x.split('|') for x in low.watch(q,seed).split('\n') if x)]
    def plain(rows,name):return [n for _,w,x,n,c in rows if w=='hit' and x==name and not c]
    # Ice Lance, ranks 1 and 2: 0.095 and 0.113 of the spell power, 30.4 and 36.6 points (EV-0237, that gives no level).
    for level,spell,points,share in ((26,1312002,30.4,.095),(28,400640,36.6,.113)):
        row=dict((q.split()[0],q.split()[1:]) for q in low.known(level,None).split('\n'))['iceLance']
        assert int(row[0])==spell and abs(float(row[1])-points)<.8 and abs(float(row[2])-share)<.006,(level,row)
    # Spirit: 45 and 116 mana in five seconds at 36 and 136 (EV-0253), five seconds after the last payment. One Frostbolt empties him, the wand
    # waits for the mana of the next one.
    for spirit,said in ((36,45),(136,116)):
        q=fight(18,{},60,dict(style='frost',finishing=0,noFireBlast=True),spirit=spirit,mp5=0,castingRegen=0,speed=.1,sp=0)
        q.mana=50 # what the third rank costs, in 2.2 seconds
        paid=[t for t,w,_,_,_ in watch(q) if w=='spend'];rate=50/(paid[1]-2.2-5)*5
        assert abs(rate-said)<2.5,(spirit,rate,said,paid[:3])
    # Each Arcane Charge: twelve hundredths of the Intellect more spell power. In 3,700 blasts and 9,900 missiles of real fights, 12 to 13.
    q=fight(40,dict(arcaneBlast=1),40,dict(style='arcane',charges=4,noFireBlast=True,finishing=0),intellect=200,sp=0,mana=1e5,spellCrit=-99,spellHit=99)
    row=dict((x.split()[0],x.split()[1:]) for x in low.known(40,None).split('\n'))
    charges=[(x-float(row['missile'][1]))/(.12*200*float(row['missile'][2])) for x in plain(watch(q),'Arcane Missiles')]
    assert max(charges)>3.99 and all(abs(x-round(x))<.01 and x<4.01 for x in charges),charges[:5]
    # A frozen target takes four times an Ice Lance: 3.8 to 3.95 in the reports, for blows whose Shatter was not told apart.
    q=fight(40,dict(iceLance=1,fingersOfFrost=2,shatter=0),200,dict(style='frost',finishing=0),sp=0,mana=1e6,spellCrit=-999,spellHit=99)
    lance=plain(watch(q),'Ice Lance');points=float(row['iceLance'][1])
    assert len(lance)>5 and all(abs(x/points/4-1)<.12 for x in lance) and abs(st.mean(lance)/points/4-1)<.05,(lance[:5],points)
    # The wand: a shot at each pace of it, no spell power, half more when it is critical, a quarter more with Wand Specialization.
    for talent,times in ((0,1),(2,1.25)):
        q=fight(30,dict(wandSpecialization=talent),60,dict(finishing=99),sp=500,speed=1.6,low=40,high=40,castSpeed=1,spellCrit=30)
        rows=watch(q);at=[t for t,w,n,_,_ in rows if w=='cast' and n=='Shoot'];hits={round(n,6) for _,w,x,n,_ in rows if w=='hit' and x=='Shoot'}
        assert len(at)>30 and all(abs(b-a-1.6)<1e-6 for a,b in zip(at,at[1:])) and hits=={40*times,60*times},(talent,at[:4],hits)
    print('Ice Lance, Spirit, the Arcane Charge, a frozen target and the wand: as in the game')
def played(vm):
    """The list follows the page; a real fight says how long the wand was in his hand and which spells he does without."""
    g=vm.globals();low=g.low;M=g.DeltaSimProfiles;D=g.DeltaSimClasses.active.combat
    def names(q):r=g.DeltaSimEngine.Run(q,60,5);return {k:v.casts for k,v in r.abilities.items()}
    b=low.sheet(30,'Orc','');b.gear[18]=5071
    d=low.settings(20,5,30)
    main=dict(frost='Frostbolt',fire='Fireball',arcane='Arcane Missiles')
    for role,spell in main.items():
        b.role=role;q=M.build(b,d);got=names(q);assert q.options.style==role and max(got,key=got.get)==spell,(role,got)
    b.role=None;assert M.build(b,d).options.style=='frost' # nobody says anything: Frost
    share=[names(M.build(b,d))['Shoot']]
    assert [M.build(low.sheet(level,'Orc',''),low.settings(20,5,level)).options.finishing for level in (12,30,50)]==[0,0,0] # no wand
    for level,want in ((12,8),(30,5),(50,4)):
        c=low.sheet(level,'Orc','');c.gear[18]=5071;assert M.build(c,low.settings(20,5,level)).options.finishing==want
    # Twelve shots in two fights, and Fire Blast in one of three: the wand has the last seconds, and the blast is left out.
    b.role='fire';q=M.build(b,d);D.played(q,vm.table_from({5019:12,2138:0,8401:9}),2)
    assert abs(q.options.finishing-6*q.bow.speed/q.castSpeed)<1e-9 and q.options.noFireBlast,(q.options.finishing,)
    got=names(q);assert abs(got['Shoot']-6)<2 and 'Fire Blast' not in got,got
    D.played(q,vm.table_from({}),2);q.mana=1e5;got=names(q);assert q.options.finishing==0 and 'Shoot' not in got,got
    print('The list of the page, the share of the wand, what a real fight shows: as asked')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--zip');ap.add_argument('--detail',action='store_true');ap.add_argument('--jit',type=int)
    a=ap.parse_args()
    if a.jit:gaps(load(True),a.jit,True);sys.exit()
    vm=load()
    ranks(vm);measured(vm);played(vm);statistics(vm);storm(vm);untouched(vm);gaps(vm,1200,a.detail)
    print('low_mage OK')
