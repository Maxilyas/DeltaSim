"""The Shaman who strikes before level 60 (docs/AVANT-60.md): the same fights as WoWSims, no error at any level, the numbers of the game.

    python tests/low_enhancement.py             every check, under a minute
    python tests/low_enhancement.py --detail    each fight, then each technique, beside the reference
    python tests/low_enhancement.py --jit 60000 as many fights as the reference played, with LuaJIT

tests/low_enhancement_refs.json holds the fights of a copy of WoWSims that accepts another level (tools/below60/enhancement.py makes them
again). What this suite holds:

1. Level 60 is untouched: a sheet that says b.at=60 gives the fights of one that says nothing, digit for digit. tests/engine.py keeps
   the prints of those.
2. The gap to WoWSims, character by character, level by level and technique by technique, and the same sheets.
3. From level 1 to 59 no talents, no hands, no missing rank and no creature ever break a fight, a fight is the same twice, nothing is
   played that he has not learned, and each stream of luck is read by one place of the code.
4. The spells: the last rank that a level learns, or the one before when the client does not know it, nothing when there is none."""
import argparse,json,math,re,statistics as st,sys
from pathlib import Path
import modules
REFS=Path('tests/low_enhancement_refs.json')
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
 local b=low.sheet(level,pick({"Orc","Dwarf","Tauren","Troll","WindshaperSkyborne"}),"",level)
 local a=armory(level)
 b.talents=build(level)
 for _,slot in ipairs(M.slots) do if a.worn[slot] and u()<.6 then b.gear[slot]=pick(a.worn[slot]) end end
 local hands=u()
 if hands<.6 and #a.two>0 then b.gear[16]=pick(a.two)
 elseif #a.one>0 then b.gear[16]=pick(a.one);if u()<.8 and #a.off>0 then b.gear[17]=pick(a.off) end end
 if hands>.97 then b.gear[16],b.gear[17]=nil,nil end
 for _,word in ipairs({"noEarth","noSpring","noWater","noFlame","noStorm","noBolt","noNova","noChain","noRage","noShield","cooldowns","bookFlame","bookStrength","bookGrace"}) do if u()<.2 then b.options[word]=u()<.5 end end
 if u()<.5 then b.options.imbue=pick({"windfury","flametongue","frostbrand","rockbiter","none"}) end
 if u()<.4 then b.options.air=pick({"wind","grace","none"}) end
 if u()<.4 then b.options.fire=pick({"magma","searing","none"}) end
 if u()<.4 then b.options.shock=pick({"earth","frost","none"}) end
 if u()<.1 then b.buffs.windfuryTotem,b.buffs.strengthOfEarthTotem=true,true end
 if u()<.4 then b.lack={[16]=math.floor(u()*5*level)} end
 if u()<.4 then b.unlearned={};for _,ranks in pairs(R) do for _,r in ipairs(ranks) do if u()<.4 then b.unlearned[r[1]]=true end end end end
 local to=math.max(1,math.min(63,level+math.floor(u()*9)-5))
 local d=low.settings(3+u()*40,u()*3,to,DeltaSimGrowth.creature(to))
 d.target.mob,d.target.count,d.target.front=math.floor(u()*11),pick({1,1,2,3,5,8}),u()<.7 or nil
 return b,d
end
local WORDS={["Lightning Bolt"]="bolt",["Lightning Bolt overload"]="echo",["Chain Lightning"]="chain",["Chain Lightning overload"]="fork",["Earth Shock"]="earth",["Frost Shock"]="frost",["Flame Shock"]="flame",["Fire Nova"]="nova",
 ["Magma Totem"]="magma",["Searing Totem"]="searing",["Strength of Earth Totem"]="strength",["Grace of Air Totem"]="grace",["Mana Spring Totem"]="spring",["Mana Tide Totem"]="tide",["Lightning Shield"]="shield",
 ["Windfury Weapon"]="windfury",["Flametongue Weapon"]="flametongue",["Frostbrand Weapon"]="frostbrand"}
function low.storm(level,k)
 local b,d=low.any(level,k)
 local p=M.build(b,d)
 if p.error then return p.error end
 local r,again=E.Run(p,3,k),E.Run(M.build(b,d),3,k)
 assert(r.dps==r.dps and r.dps>=0 and r.dps<1e5,"a strange number")
 for i=1,3 do assert(r.samples[i]==again.samples[i],"not the same twice") end
 local known,c=D.known(p),E.Prepare(p)
 for name,a in pairs(r.abilities) do assert(a.casts+a.hits+a.ticks==0 or not WORDS[name] or not known[WORDS[name]].none,name.." is not learned at level "..level) end
 local rage=r.abilities["Rage of the Farseer"]
 assert(c.long or not rage or rage.casts==0,"what comes back in three minutes is not kept for one creature")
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
 for level=3,59,4 do for k=1,6 do low.places(level,k,seen) end end
 for name,places in pairs(seen) do
  local many=0
  for _ in pairs(places) do many=many+1 end
  n=n+1;if many>1 then out[#out+1]=name end
 end
 table.sort(out);return n,table.concat(out,",")
end
-- ---- what he knows, and what the fight makes of it
function low.spells(level,missing)
 local out={}
 for word,row in pairs(D.known({level=level,unlearned=missing})) do if R[word] and not row.none then out[#out+1]=word..":"..row.id end end
 table.sort(out);return table.concat(out," ")
end
function low.row(level,word) return D.known({level=level})[word] end
'''
def load(jit=False):
    if jit:
        import lupa.luajit21 as J
        keep=modules.LuaRuntime;modules.LuaRuntime=J.LuaRuntime
        try:vm=modules.load('SHAMAN.enhancement')
        finally:modules.LuaRuntime=keep
    else:vm=modules.load('SHAMAN.enhancement')
    vm.execute('DeltaSimArmory.extend()');vm.execute(LUA,name='tests/low_enhancement.py')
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
    if r.get('lack'):b.lack=vm.table_from({16:r['lack']})
    if r.get('unlearned'):b.unlearned=vm.table_from({i:True for i in r['unlearned']})
    d=low.settings(r['seconds'],r['spread'],r['foe'],vm.globals().DeltaSimGrowth.creature(r['foe']))
    d.target.front=r['front'] or None
    if r.get('mob'):d.target.mob=r['mob']
    if r.get('count'):d.target.count=r['count']
    return b,d
OWN={'Main Hand','Windfury Weapon','Windfury Totem','Stormstrike','Lightning Bolt','Lightning Bolt overload','Chain Lightning','Chain Lightning overload','Earth Shock','Frost Shock','Flame Shock','Fire Nova','Magma Totem','Searing Totem',
 'Lightning Shield','Flametongue Weapon','Frostbrand Weapon'} # the rest: 'effect'
KEYS=('strength','agility','intellect','spirit','mana','ap','sp','hit','spellHit','crit','spellCrit','hasteMult')
def gaps(vm,n,detail=False,only=None,file=REFS):
    data=json.loads(Path(file).read_text(encoding='utf-8'));low=vm.globals().low
    by,parts,count=dict(),dict(),0
    for j,r in enumerate(data['rows']):
        if only and not only(r):continue
        b,d=sheet(vm,r);m=n*20//r['seconds'];got=low.play(b,d,m,(j+1)*max(n,1000));count+=1
        assert not isinstance(got,str),(r['kind'],r['level'],got)
        dps,sd,names,p,c=got;mine={}
        for x in names.split(';'):
            name,*v=x.split('|');name=name.replace(' burn','');name=name if name in OWN else 'effect';w=mine.setdefault(name,[0]*8)
            for i,q in enumerate(v):w[i]+=float(q)
        gap=100*(dps/r['dps']-1);chance=100*math.hypot(sd/m**.5,r['sd']/r['n']**.5)/r['dps']
        if detail:
            print('%3d %-14s level %d against %d, %d s, %s x%d %s %s %-24s WoWSims %7.2f  here %7.2f  %+.2f %% (chance %.2f)'%(j,r['kind'],r['level'],r['foe'],r['seconds'],'face' if r['front'] else 'back',r.get('count') or 1,p.mh.type,c.ways.imbue,r['talents'],r['dps'],dps,gap,chance))
        if detail=='full':
            for name in sorted(set(mine)|set(r['by']),key=lambda k:-(r['by'].get(k) or mine[k])[0]):
                a,b_=r['by'].get(name),mine.get(name)
                if a:print('      %-24s WoWSims  dps %.3f casts %.3f hits %.3f crits %.3f glance %.3f block %.3f miss %.3f dodge %.3f parry %.3f ticks %.3f (%.3f)'%(name,*a))
                if b_ and any(b_):print('      %-24s here     dps %.3f casts %.3f hits %.3f crits %.3f glance %.3f             miss %.3f avoided %.3f         ticks %.3f'%(name,*b_))
        # The sheet is that of the reference.
        for k,w in zip(KEYS,r['stats']):assert abs(p[k]-w)<1e-3,(r['kind'],r['level'],k,'WoWSims',w,'here',p[k])
        # What he dodges and parries, before what the level of the creature takes back.
        for k,w in zip(('dodges','parries'),r['stats'][12:] if r['front'] else ()):
            here=100*c[k]+.2*min(3,r['foe']-r['level']) if c[k] else 0
            assert abs(here-w)<1e-3,(r['kind'],r['level'],k,'WoWSims',w,'here',here)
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
 if known and known.role=="enhancement" and known.gear then b=M.preset(k,k%2==0,"Orc") end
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
    streams,shared=vm.globals().low.shared()
    shared=[n for n in shared.split(',') if not re.fullmatch(r'(\d+ (hit|skill|burst))?',n)] # a summoned creature reads its own (tests/engine.py)
    assert not shared and streams>50,(streams,shared)
    print('%d characters of any talents, levels 1 to 59: no error, the same fights twice, nothing that is not learned, %d streams read by one place each'%(fought,streams))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--zip');ap.add_argument('--detail',action='store_true');ap.add_argument('--jit',type=int)
    a=ap.parse_args()
    if a.jit:gaps(load(True),a.jit,True);sys.exit()
    vm=load()
    untouched(vm);storm(vm);gaps(vm,1200,a.detail)
    print('low_enhancement OK')
