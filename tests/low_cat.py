"""The Druid who fights as a cat before level 60 (docs/AVANT-60.md): the same fights as WoWSims, no error at any level, the numbers of the game.

    python tests/low_cat.py             every check, under a minute
    python tests/low_cat.py --detail    each fight, then each technique, beside the reference
    python tests/low_cat.py --jit 60000 as many fights as the reference played, with LuaJIT

tests/low_cat_refs.json holds the fights of a copy of WoWSims that accepts another level (tools/below60/cat.py makes them
again). What this suite holds:

1. Level 60 is untouched: a sheet that says b.at=60 gives the fights of one that says nothing, digit for digit. tests/engine.py keeps
   the prints of those.
2. The gap to WoWSims, character by character, level by level and technique by technique, and the same sheets.
3. From the level of his form to 59 no talents, no hands, no missing rank and no creature ever break a fight, a fight is the same twice,
   nothing is played that he has not learned, and each stream of luck is read by one place of the code.
4. The techniques: the last rank that a level learns, or the one before when the client does not know it, nothing when there is none. A
   talent teaches its own at any level: an account can hold five points in advance (Legacy). No form, no fight.
5. What real Cats did since 5 December 2026: the mean hit of each technique at each rank."""
import argparse,json,math,re,statistics as st,sys
from pathlib import Path
import modules
REFS=Path('tests/low_cat_refs.json')
LUA=r'''
local M,C,E,db=DeltaSimProfiles,DeltaSimCharacter,DeltaSimEngine,DeltaSimCatalog
local D,R=DeltaSimClasses.active.combat,DeltaSimStrikeRanks
low={}
-- The sheet of a recorded fight and its settings.
function low.sheet(level,race,talents,at)
 return {gear={},ench={},suffix={},talents=C.ParseTalentString(talents) or {},buffs={},consumes={},stones={},poisons={},options={},race=race,level=level,at=at,warnings={},name="low"}
end
function low.settings(seconds,spread,level,armor)
 return {duration=seconds,durationVariation=spread,rates={},target={level=level,armor=armor}}
end
function low.play(b,d,n,seed)
 local p=M.build(b,d)
 if p.error then return p.error end
 local r=E.Run(p,n,seed)
 local out={}
 for name,a in pairs(r.abilities) do out[#out+1]=string.format("%s|%.17g|%.9g|%.9g|%.9g|%.9g|%.9g|%.9g|%.9g",name,a.dps,a.casts,a.hits,a.crits,a.glance or 0,a.miss,a.dodge,a.ticks) end
 return r.dps,r.stdev,table.concat(out,";"),p,E.Prepare(p)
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
-- One account in three has the first talent point up to five levels early.
local function build(level)
 local t,left,tries={},math.min(51,math.max(0,level-9)+math.max(0,math.floor(u()*15)-9)),0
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
   if M.fits(i,16) and i.speed and i.low then local l=i.hand==4 and a.two or a.one;l[#l+1]=id end
   if M.fits(i,17) then a.off[#a.off+1]=id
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
 local b=low.sheet(level,pick({"NightElf","Tauren","HighOrderSkyborne","WindshaperSkyborne"}),"",level)
 local a=armory(level)
 b.talents=build(level)
 for _,slot in ipairs(M.slots) do if a.worn[slot] and u()<.6 then b.gear[slot]=pick(a.worn[slot]) end end
 local hands=u()
 if hands<.6 and #a.two>0 then b.gear[16]=pick(a.two)
 elseif #a.one>0 then b.gear[16]=pick(a.one);if u()<.8 and #a.off>0 then b.gear[17]=pick(a.off) end end
 if hands>.97 then b.gear[16],b.gear[17]=nil,nil end
 for _,word in ipairs({"noRip","noRake","noFaerie","noShift","noInnervate","bloodless","bleeding","ready","cooldowns","bookBite"}) do if u()<.2 then b.options[word]=u()<.6 or nil end end
 if u()<.3 then b.options.place=pick({"front","side"}) end
 if u()<.1 then b.buffs.windfuryTotem=true end
 if u()<.4 then b.lack={[16]=math.floor(u()*5*level)} end
 if u()<.4 then b.unlearned={};for word,ranks in pairs(R) do for _,r in ipairs(ranks) do if u()<.4 and (word~="form" or u()<.1) then b.unlearned[r[1]]=true end end end end
 local to=math.max(1,math.min(63,level+math.floor(u()*9)-5))
 local d=low.settings(3+u()*40,u()*3,to,DeltaSimGrowth.creature(to))
 d.target.mob,d.target.count,d.target.front=math.floor(u()*11),pick({1,1,2,3,5,8}),u()<.7 or nil
 return b,d
end
local WORDS={Claw="claw",Shred="shred",Rake="rake",Rip="rip",["Ferocious Bite"]="bite",Ravage="ravage",["Faerie Fire"]="faerie",Innervate="innervate"}
function low.storm(level,k)
 local b,d=low.any(level,k)
 local p=M.build(b,d)
 if p.error then return p.error end
 local r,again=E.Run(p,3,k),E.Run(M.build(b,d),3,k)
 assert(r.dps==r.dps and r.dps>=0 and r.dps<1e5,"a strange number")
 for i=1,3 do assert(r.samples[i]==again.samples[i],"not the same twice") end
 local known,c=D.known(p),E.Prepare(p)
 for name,a in pairs(r.abilities) do assert(a.casts+a.hits+a.ticks==0 or not WORDS[name] or known[WORDS[name]],name.." is not learned at level "..level) end
 local light=r.abilities["Elune's Light"]
 assert(c.long or not light or light.casts==0,"what comes back in three minutes is not kept for one creature")
 return r.dps
end
-- Where each stream of luck is read (tests/engine.py, streams).
function low.places(level,k,seen)
 local b,d=low.any(level,k)
 local p=M.build(b,d)
 if p.error then return end
 local make=E.Streams
 E.Streams=function(s)
  local r=make(s)
  return setmetatable({},{__newindex=function(_,name,v) r[name]=v end,__index=function(_,name)
   local n=2
   local at=debug.getinfo(n,"S")
   while at.linedefined==at.lastlinedefined do n=n+1;at=debug.getinfo(n,"S") end
   seen[name]=seen[name] or {}
   seen[name][at.source.."/"..at.linedefined]=true
   return r[name]
  end})
 end
 local ok,why=pcall(E.Run,p,1,k)
 E.Streams=make
 assert(ok,why)
end
function low.shared()
 local seen,out,n={},{},0
 for level=20,59,3 do for k=1,6 do low.places(level,k,seen) end end
 for name,places in pairs(seen) do
  local many=0
  for _ in pairs(places) do many=many+1 end
  n=n+1;if many>1 then out[#out+1]=name end
 end
 table.sort(out);return n,table.concat(out,",")
end
-- ---- what he knows, and what the fight makes of it
function low.techniques(level,missing)
 local out={}
 for word,row in pairs(D.known({level=level,unlearned=missing})) do out[#out+1]=word..":"..row[1] end
 table.sort(out);return table.concat(out," ")
end
-- What a technique deals on the average before any armor, with this paw, this attack power, so many combo points and so much energy left
-- (DruidCatCombat.lua). The second value is its rank.
function low.hit(word,level,talents,paw,ap,points,energy)
 local b=low.sheet(level,"Tauren","",level)
 b.gear[16]=854 -- Quarter Staff
 local p=M.build(b,low.settings(20,5,level,500))
 p.talents={}
 for k,v in pairs(talents) do p.talents[k]=v end
 local c=E.Prepare(p)
 local blow,burn=paw+ap/14,.065*ap
 local rank=c.known[word=="rake tick" and "rake" or word]
 return word=="white" and blow*c.might or word=="claw" and (blow+c.claw)*1.4*c.fury or word=="shred" and (blow+c.shred)*2*c.fury or word=="ravage" and (blow+c.ravage)*4.35*c.might
  or word=="rake" and (c.rake+burn)*c.fury or word=="rake tick" and (c.scratch+burn)*c.rend*c.fury*c.genesis or word=="rip" and (c.rip+c.tear*points+.0114*math.min(points,4)*ap)*c.rend*c.might*c.genesis
  or word=="bite" and (c.bite+c.biteEach*points+energy*c.biteBurn+.037*points*ap)*c.might,rank and rank[1] or 0
end
-- A talent that teaches a technique, with the points of an account that has them early: how often he plays it. Then the sentence of who has
-- no form.
function low.taught(level,code,word)
 local b=low.sheet(level,"Tauren",code,level)
 b.gear[16]=854
 local p=M.build(b,low.settings(40,5,level,DeltaSimGrowth.creature(level)))
 if p.error then return p.error end
 local a=E.Run(p,100,3).abilities[word];return a and a.casts or 0
end
'''
def load(jit=False):
    if jit:
        import lupa.luajit21 as J
        keep=modules.LuaRuntime;modules.LuaRuntime=J.LuaRuntime
        try:vm=modules.load('DRUID.cat')
        finally:modules.LuaRuntime=keep
    else:vm=modules.load('DRUID.cat')
    vm.execute('DeltaSimArmory.extend()');vm.execute(LUA,name='tests/low_cat.py')
    return vm
def rows():return json.loads(REFS.read_text(encoding='utf-8'))['rows']
def sheet(vm,r):
    """The character of a recorded fight and its settings, as the engine takes them."""
    low=vm.globals().low
    b=low.sheet(r['level'],r['race'],r['talents'],r['level'])
    for slot,id,suffix in r['gear']:
        b.gear[slot]=id
        if suffix:b.suffix[slot]=suffix
    for slot,id in r.get('ench',{}).items():b.ench[int(slot)]=id
    for k,v in r.get('options',{}).items():b.options[k]=v
    if r.get('unlearned'):b.unlearned=vm.table_from({i:True for i in r['unlearned']})
    d=low.settings(r['seconds'],r['spread'],r['foe'],vm.globals().DeltaSimGrowth.creature(r['foe']))
    d.target.front=r['front'] or None
    if r.get('mob'):d.target.mob=r['mob']
    if r.get('count'):d.target.count=r['count']
    return b,d
OWN={'Paw','Claw','Shred','Rake','Rip','Ferocious Bite','Ravage'} # the rest: 'effect'
KEYS=('strength','agility','intellect','spirit','mana','ap','maxHealth','hit','spellHit','crit','spellCrit','hasteMult')
def gaps(vm,n,detail=False,only=None,file=REFS):
    data=json.loads(Path(file).read_text(encoding='utf-8'));low=vm.globals().low
    by,parts,count=dict(),dict(),0
    for j,r in enumerate(data['rows']):
        if only and not only(r):continue
        b,d=sheet(vm,r);m=n*20//r['seconds'];got=low.play(b,d,m,(j+1)*max(n,1000));count+=1
        assert not isinstance(got,str),(r['kind'],r['level'],got)
        dps,sd,names,p,c=got;mine={}
        for x in names.split(';'):
            name,*v=x.split('|');name=name if name in OWN else 'effect';w=mine.setdefault(name,[0]*8)
            for i,q in enumerate(v):w[i]+=float(q)
        gap=100*(dps/r['dps']-1);chance=100*math.hypot(sd/m**.5,r['sd']/r['n']**.5)/r['dps']
        if detail:
            print('%3d %-14s level %d against %d, %d s, %s x%d %s %s %-24s WoWSims %7.2f  here %7.2f  %+.2f %% (chance %.2f)'%(j,r['kind'],r['level'],r['foe'],r['seconds'],'face' if r['front'] else 'back',r.get('count') or 1,r['race'][:6],p.options.place,r['talents'],r['dps'],dps,gap,chance))
        if detail=='full':
            for name in sorted(set(mine)|set(r['by']),key=lambda k:-(r['by'].get(k) or mine[k])[0]):
                a,b_=r['by'].get(name),mine.get(name)
                if a:print('      %-24s WoWSims  dps %.3f casts %.3f hits %.3f crits %.3f glance %.3f block %.3f miss %.3f dodge %.3f parry %.3f ticks %.3f (%.3f)'%(name,*a))
                if b_ and any(b_):print('      %-24s here     dps %.3f casts %.3f hits %.3f crits %.3f glance %.3f             miss %.3f avoided %.3f         ticks %.3f'%(name,*b_))
        # The sheet is that of the reference.
        for k,w in zip(KEYS,r['stats']):assert abs(p[k]-w)<1e-3,(r['kind'],r['level'],k,'WoWSims',w,'here',p[k])
        # A fight and a half per cent apart at most, chance taken away.
        assert abs(gap)<1.5+3*chance,(r['kind'],r['level'],r['foe'],'WoWSims',r['dps'],'here',dps,'gap',gap,'chance',chance)
        for key in (('level',r['level']),('kind',r['kind']),('all','')):by.setdefault(key,[]).append((gap,chance))
        for name in set(r['by'])|set(mine):
            q=parts.setdefault(name,[0,0]);q[0]+=(mine.get(name,[0])[0]-r['by'].get(name,[0])[0])/r['dps'];q[1]+=r['by'].get(name,[0])[0]/r['dps']
    for (what,key),l in sorted(by.items(),key=lambda q:(q[0][0]=='all',q[0][0],str(q[0][1]))):
        mean=st.mean(g for g,_ in l);chance=math.hypot(*(c for _,c in l))/len(l)
        if detail or what=='all':print('%s %s: %d characters, %+.2f %% (chance %.2f), %.2f %% apart on average, %.2f %% at most, each %.2f times its chance (0.80 for chance alone)'%(what,key,len(l),mean,chance,st.mean(abs(g) for g,_ in l),max(abs(g) for g,_ in l),st.mean(abs(g)/c for g,c in l)))
        # The mean of a group: half a per cent, chance taken away.
        assert abs(mean)<.5+3*chance,(what,key,mean,chance)
    for name,(off,share) in sorted(parts.items(),key=lambda q:-q[1][1]):
        off,share=100*off/count,100*share/count
        if detail:print('  %-26s %5.1f %% of the damage, %+.2f points apart'%(name,share,off))
        assert abs(off)<.25,(name,'points of the whole',off)
    print('%d fights below level 60 beside WoWSims, %d here for each: OK'%(count,n))

def untouched(vm):
    """b.at=60, no missing point and no missing rank, or none of the three words: the same digits."""
    vm.execute(r'''function low.sixty(k)
 local M=DeltaSimProfiles
 local b,d=low.any(60,k)
 b.lack,b.unlearned,b.at,d.target.front=nil,nil,nil,nil
 local known=DeltaSimClasses.active.builds[k]
 if known and known.role=="cat" and known.gear then b=M.preset(k,k%2==0,"Tauren") end
 if M.build(b,d).error then return 0 end
 local plain=low.print(b,d,3,k)
 b.at=60;assert(low.print(b,d,3,k)==plain,"b.at=60 changes a fight of level 60")
 b.lack,b.unlearned={},{};assert(low.print(b,d,3,k)==plain,"an empty list changes a fight of level 60")
 d.target.front=false;assert(low.print(b,d,3,k)==plain,"behind is not the default")
 d.target.front=true
 return low.print(b,d,3,k)==plain and 1 or 2
end''')
    seen=[vm.globals().low.sixty(k) for k in range(1,41)];count=len(seen)-seen.count(0)
    assert count>30 and seen.count(2)>.5*count,seen # in front, most fights change: the others say where he stands
    print('Level 60, %d characters: the same digits with b.at, b.lack and b.unlearned that say nothing'%count)

def ranks(vm):
    g=vm.globals();table={w:[tuple(q.values()) for q in v.values()] for w,v in g.DeltaSimStrikeRanks.items() if w not in('paws','weaker')}
    assert set(table)=={'form','claw','shred','ravage','rake','rip','bite','faerie','innervate','omen','poised','bear','maul','gore','swipe','lacerate'}
    for level in range(1,61):
        want=' '.join(sorted('%s:%d'%(w,[q[0] for q in l if q[1]<=level][-1]) for w,l in table.items() if any(q[1]<=level for q in l)))
        assert g.low.techniques(level)==want,(level,g.low.techniques(level),want)
    # The last rank of each one is not learned: the one before. None is: nothing.
    last={l[-1][0]:True for l in table.values()}
    assert g.low.techniques(60,vm.table_from(last))==' '.join(sorted('%s:%d'%(w,l[-2][0]) for w,l in table.items() if len(l)>1))
    assert g.low.techniques(60,vm.table_from({q[0]:True for l in table.values() for q in l}))==''
    # Thirty-one points at level 36, four of them early: Shifting Power gives its energy. Under the level of his form he does not fight.
    code='-50230002123112125001'
    assert g.low.taught(36,code,'Shifting Power')>1,g.low.taught(36,code,'Shifting Power')
    assert g.DeltaSimClasses.active.combat.first==20 and isinstance(g.low.taught(19,'','Claw'),str) and g.low.taught(20,'','Claw')>2
    print('Ranks: the last one of each level, the one before when it is not learned, no fight before the form of level 20, Shifting Power as soon as his talent')

# The mean hit of a rank in real fights, before armor: his level, his talents that count, his paw, his attack power without the paw that a
# log counts in it, combo points, the energy left, the mean, how many hits. One outfit for each rank, of the 30 that struck as a cat.
HITS=(('white',0,34,{},29.4,489,0,0,62.6,815),
 ('claw',1082,21,{'savageFury':1},8.9,291,0,0,82.2,231),('claw',3029,30,{},22.9,360,0,0,117.6,300),('claw',5201,44,{'savageFury':2},31.4,587,0,0,200.3,46),
 ('shred',5221,20,{},13.9,289,0,0,112.3,87),('shred',6800,30,{'savageFury':2},27.8,480,0,0,206.2,20),('ravage',6785,34,{'savageFury':2},29.4,491,0,0,460.6,21),
 ('rake',1822,29,{},20.4,322,0,0,47.8,145),('rake',1823,34,{'savageFury':2},29.4,501,0,0,78.4,79),('rake',1824,44,{'savageFury':2},31.4,585,0,0,99.5,35),
 ('rake tick',1822,29,{'genesis':5},20.4,322,0,0,44.9,256),('rake tick',1823,35,{'savageFury':2,'rendAndTear':1},24.3,463,0,0,62.6,165),('rake tick',1824,50,{'naturalist':5,'savageFury':2,'rendAndTear':5},40.4,835,0,0,119.8,138),
 ('rip',1079,21,{},8.9,278,1,0,12.3,138),('rip',9492,29,{'genesis':5},20.4,326,1,0,19.3,164),('rip',9493,42,{'rendAndTear':5},40.4,517,5,0,98.9,16),('rip',9752,50,{'naturalist':5,'rendAndTear':5},40.4,848,2,0,76.9,67),
 ('bite',1328618,30,{},22.9,365,4,25,199.4,16),('bite',22568,34,{},29.4,446,4,8,282.7,16))
def measured(vm):
    off=[]
    for word,spell,level,talents,paw,ap,points,energy,mean,n in HITS:
        got,rank=vm.globals().low.hit(word,level,vm.table_from(talents),paw,ap,points,energy)
        assert not spell or rank==spell,(word,level,rank,spell)
        off.append(mean/got-1);assert abs(off[-1])<.06,(word,spell,level,'real',mean,'here',got)
    print('Real hits: %d of them, %.1f %% apart on average, %.1f %% at most'%(len(off),100*st.mean(map(abs,off)),100*max(map(abs,off))))

def storm(vm,each=16):
    said,fought=set(),0
    for level in range(20,60):
        for k in range(1,each+1):
            got=vm.globals().low.storm(level,k)
            if isinstance(got,str):said.add(got)
            else:fought+=1
    assert fought>.85*40*each and len(said)<=1,(fought,said) # who does not know his form says so
    streams,shared=vm.globals().low.shared()
    shared=[n for n in shared.split(',') if not re.fullmatch(r'(\d+ (hit|skill|burst))?',n)] # a summoned creature reads its own (tests/engine.py)
    assert not shared and streams>25,(streams,shared)
    print('%d characters of any talents, levels 20 to 59: no error, the same fights twice, nothing that is not learned, %d streams read by one place each'%(fought,streams))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--zip');ap.add_argument('--detail',action='store_true');ap.add_argument('--jit',type=int)
    a=ap.parse_args()
    if a.jit:gaps(load(True),a.jit,True);sys.exit()
    vm=load()
    ranks(vm);measured(vm);untouched(vm);storm(vm);gaps(vm,1200,a.detail)
    print('low_cat OK')
