"""The Hunter at every level (docs/AVANT-60.md): the same fights as WoWSims, no error at any level, the numbers of the game.

    python tests/low_hunter.py             every check, about a minute
    python tests/low_hunter.py --detail    each fight, then each technique, beside the reference
    python tests/low_hunter.py --jit 40000 as many fights as the reference played, with LuaJIT

tests/low_hunter_refs.json holds the fights of a copy of WoWSims that accepts another level (tools/below60/hunter.py makes them again):
forty thousand for each character. What this suite holds:

1. Level 60 is untouched by the words of the beta: b.at=60, b.lack, b.unlearned and b.shots that say nothing change no digit.
   tests/engine.py keeps the prints of those fights.
2. The gap to WoWSims, character by character, level by level and technique by technique: the three ways to fight, the nineteen families of
   pets, crowds, sets, races. At level 60, the creature that looks at the pet, and what the published builds never show.
3. From level 1 to 59 no talents, no weapon, no bow, no pet, no missing rank and no creature ever break a fight, and a fight is the same
   twice.
4. His techniques and those of his pet: the last rank that a level learns, or the one before when the client does not know it.
5. What was measured in real fights below level 60: what his shots cost and deal, the blows of his pet, what he shoots with, and which side
   of the creature each of them meets."""
import argparse,json,math,statistics as st,sys
from pathlib import Path
import modules
REFS=Path('tests/low_hunter_refs.json')
LUA=r'''
local M,C,E,db=DeltaSimProfiles,DeltaSimCharacter,DeltaSimEngine,DeltaSimCatalog
local ranks=DeltaSimHunterRanks
low={}
-- The sheet of a recorded fight and its settings.
function low.sheet(level,race,talents,at)
 return {gear={},ench={},suffix={},talents=C.ParseTalentString(talents) or {},buffs={},consumes={},stones={},poisons={},options={pet="PetNone",style="mm"},race=race,level=level,at=at,warnings={},name="low"}
end
function low.settings(seconds,spread,level,armor)
 return {duration=seconds,durationVariation=spread,rates={},target={level=level,armor=armor}}
end
function low.play(b,d,n,seed)
 local p=M.build(b,d)
 if p.error then return p.error end
 local r=E.Run(p,n,seed)
 local out={}
 for name,a in pairs(r.abilities) do out[#out+1]=string.format("%s|%.17g|%.6g",name,a.dps,a.casts) end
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
local talents,pets,words,skills={},{},{},{}
for _,tree in ipairs(DeltaSimData.talentTrees) do for _,q in ipairs(tree.talents) do talents[#talents+1]={q.key,q.max} end end
for key in pairs(DeltaSimClasses.active.families) do pets[#pets+1]=key end
for word,l in pairs(ranks) do if type(l)=="table" and type(l[1])=="table" then words[#words+1]=word end end
for word in pairs(ranks.pet) do skills[#skills+1]=word end
table.sort(pets);table.sort(words);table.sort(skills)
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
 local b=low.sheet(level,pick({"Human","Dwarf","NightElf","Undead","Troll","Tauren","Orc","HighOrderSkyborne","WindshaperSkyborne"}),"",level)
 local a=armory(level)
 b.talents=build(level)
 for _,slot in ipairs(M.slots) do if a.worn[slot] and u()<(slot==18 and .95 or .6) then b.gear[slot]=pick(a.worn[slot]) end end
 local hands=u()
 if hands<.5 and #a.two>0 then b.gear[16]=pick(a.two)
 elseif #a.one>0 then b.gear[16]=pick(a.one);if u()<.7 and #a.off>0 then b.gear[17]=pick(a.off) end end
 if hands>.97 then b.gear[16],b.gear[17]=nil,nil end
 b.options={style=pick({"mm","bm","sv","sv_melee","sv_weave"}),pet=u()<.9 and pick(pets) or nil}
 for _,o in ipairs({"noRapid","noTrap","noVolley","noSting","noArcane","noAimed","noMulti","noClip","noSniper","spares","growl","multi","intimidation","cobra","noQuiver","cooldowns"}) do if u()<.3 then b.options[o]=true end end
 if u()<.3 then b.options.ammo=pick({0,1.5,3.5,7.5,13,17.5}) end
 if u()<.3 then b.options.quiver=pick({0,10,11,12,13,14,15}) end
 if u()<.3 then b.options.petSpeed=pick({.74,.8,1.17,1.25,1.33,1.43,1.54,1.67,2}) end
 if u()<.4 then b.shots={ammo=u()<.7 and pick({1.5,7.5,13}) or nil,quiver=u()<.7 and pick({0,10,12}) or nil} end
 if u()<.4 then b.lack={[16]=math.floor(u()*5*level),[17]=math.floor(u()*5*level),[18]=math.floor(u()*5*level)} end
 if u()<.4 then
  b.unlearned={}
  for _,word in ipairs(words) do for _,r in ipairs(ranks[word]) do if u()<.4 then b.unlearned[r[1]]=true end end end
  for _,word in ipairs(skills) do for _,r in ipairs(ranks.pet[word]) do if u()<.4 then b.unlearned[r[1]]=true end end end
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
-- ---- what he knows, and his pet
function low.spells(level,missing,talents)
 local out,p={},{level=level,unlearned=missing,baseMana=1000,talents=talents or {}}
 local known=DeltaSimClasses.active.combat.known(p)
 for word,k in pairs(known) do if word=="pet" then for skill,q in pairs(k) do out[#out+1]="pet."..skill..":"..q.spell end elseif type(k)=="table" then out[#out+1]=word..":"..k.spell end end
 table.sort(out);return table.concat(out," ")
end
-- ---- a blow at a time: name|mode|amount before the armor|what it dealt|critical, or miss, dodge...
function low.watch(p,fights,seed)
 local log={}
 E.trace={attack=function(t,name,mode,amount) log[#log+1]=string.format("%.6f|%s|%s|%.9g",t,name,mode or "",amount or 0) end}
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
        try:vm=modules.load('HUNTER')
        finally:modules.LuaRuntime=keep
    else:vm=modules.load('HUNTER')
    vm.execute('DeltaSimArmory.extend()');vm.execute(LUA,name='tests/low_hunter.py')
    return vm
def sheet(vm,r):
    """The character of a recorded fight and its settings, as the engine takes them."""
    low=vm.globals().low
    b=low.sheet(r['level'],r['race'],r['talents'],r['level'])
    for slot,id,suffix in r['gear']:
        b.gear[slot]=id
        if suffix:b.suffix[slot]=suffix
    for k,v in r['options'].items():b.options[k]=v
    if r.get('lack'):b.lack=vm.table_from({16:r['lack'][0],17:r['lack'][1],18:r['lack'][2]})
    d=low.settings(r['seconds'],r['spread'],r['foe'],vm.globals().DeltaSimGrowth.creature(r['foe']))
    d.target.front=r['front'] or None
    if r.get('mob'):d.target.mob=r['mob']
    if r.get('count'):d.target.count=r['count']
    return b,d

def gaps(vm,n,detail=False):
    """n: how many fights of twenty seconds. A longer one has more in it: fewer of them say as much."""
    data=json.loads(REFS.read_text(encoding='utf-8'));rows=data['rows'];low=vm.globals().low
    by,parts=dict(),dict()
    for j,r in enumerate(rows):
        b,d=sheet(vm,r);few=max(100,round(n*20/r['seconds']));got=low.play(b,d,few,(j+1)*max(n,1000))
        assert not isinstance(got,str),(r['kind'],r['level'],got)
        if n>2000:vm.execute('collectgarbage()') # LuaJIT falls behind in a long comparison
        dps,sd,names=got;mine={}
        for name,v,_ in (x.split('|') for x in names.split(';')):name=name.split(' (R')[0];mine[name]=mine.get(name,0)+float(v) # a low rank, at level 60
        gap=100*(dps/r['dps']-1);chance=100*math.hypot(sd/few**.5,r['sd']/data['fights']**.5)/r['dps']
        if detail:
            print('%-7s %-8s level %d against %d, %3d s, %s x%d %-11s  WoWSims %7.2f  here %7.2f  %+.2f %% (chance %.2f)'%(r['kind'],r['options']['style'],r['level'],r['foe'],r['seconds'],'face' if r['front'] else 'back',r.get('count') or 1,r['options']['pet'],r['dps'],dps,gap,chance))
        # A fight and a half per cent apart at most, chance taken away.
        assert abs(gap)<1.5+3*chance,(r['kind'],r['options'],r['level'],r['foe'],'WoWSims',r['dps'],'here',dps,'gap',gap,'chance',chance)
        for key in (('level',r['level']),('kind',r['kind']),('way',r['options']['style']),('all','')):by.setdefault(key,[]).append((gap,chance))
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
    print('%d fights from level %d to level %d beside WoWSims, as much as %d of twenty seconds here for each: OK'%(len(rows),min(r['level'] for r in rows),max(r['level'] for r in rows),n))

def untouched(vm):
    """b.at=60, no missing point, no missing rank and nothing in his bags, or none of the four words: the same digits."""
    vm.execute(r'''function low.sixty(k)
 local M=DeltaSimProfiles
 local b,d=low.any(60,k)
 b.lack,b.unlearned,b.shots,b.at,d.target.front=nil,nil,nil,nil,nil
 if DeltaSimPresets[k] then b=M.preset(k,k%2==0,"Orc") end
 if M.build(b,d).error then return 0 end
 local plain=low.print(b,d,3,k)
 b.at=60;assert(low.print(b,d,3,k)==plain,"b.at=60 changes a fight of level 60")
 b.lack,b.unlearned,b.shots={},{},{};assert(low.print(b,d,3,k)==plain,"an empty list changes a fight of level 60")
 -- At level 60 his sheet says what he shoots with, not his bags.
 b.shots={ammo=1.5,quiver=0};assert(low.print(b,d,3,k)==plain,"his bags change a fight of level 60")
 d.target.front=false;assert(low.print(b,d,3,k)==plain,"behind is not the default")
 d.target.front=true
 return low.print(b,d,3,k)==plain and 1 or 2
end''')
    seen=[vm.globals().low.sixty(k) for k in range(1,41)];count=len(seen)-seen.count(0)
    assert count>30 and seen.count(2)>.6*count,seen # in front, a fight changes as soon as there is a pet
    print('Level 60, %d characters: the same digits with b.at, b.lack, b.unlearned and b.shots that say nothing'%count)

def storm(vm,each=12):
    said,fought=set(),0
    for level in range(1,60):
        for k in range(1,each+1):
            got=vm.globals().low.storm(level,k)
            if isinstance(got,str):said.add(got)
            else:fought+=1
    assert fought>.75*59*each and len(said)<=2,(fought,said) # who shoots needs a bow, who strikes a weapon: they say so
    print('%d characters of any talents, levels 1 to 59: no error, the same fights twice'%fought)

GIFTS=dict(hawk='summonHawk',sniper='sniperShot',kick='striderKick',trueshot='trueshotAura')
def bare(vm):
    """One Hunter read in the game at levels 42, 43, 46 and 47, his pieces taken off: Agility, Intellect, mana. Never a step back in between."""
    at=lambda level:vm.globals().DeltaSimGrowth.bare("Human",level)
    for level,agi,int_,mana in ((42,83,46,1180),(43,85,46,1210),(46,91,49,1300),(47,93,50,1330)):
        t=at(level);assert (t.agi,t.int,t.mana,t.rap)==(agi,int_,mana,2*level-20),(level,t.agi,t.int,t.mana,t.rap)
    for level in range(41,51):
        a,b=at(level-1),at(level);a,b=[(t.agi,t.int,t.mana) for t in (a,b)]
        assert b[0]>=a[0] and b[1]>=a[1] and b[2]>a[2] and b[0]-a[0]<=3,(level,a,b)
    print('The bare Hunter: four sheets of the game, to the point, and a level never takes anything away')

def ranks(vm):
    g=vm.globals();R=g.DeltaSimHunterRanks
    table={w:[tuple(q.values()) for q in v.values()] for w,v in R.items() if w not in ('percent','pet','creature','quiver')}
    assert set(table)=={'sting','arcane','aimed','multi','sniper','volley','mark','aspect','beast','trueshot','rapid','raptor','mongoose','clip','kick','immolation','explosive','hawk'},sorted(table)
    table.update({'pet.'+w:[tuple(q.values()) for q in v.values()] for w,v in R.pet.items()})
    def want(level,missing=(),talents=()):
        out=[]
        for w,l in table.items():
            mine=[q[0] for q in l if q[1]<=level and q[0] not in missing]
            if mine:out.append('%s:%d'%(w,mine[-1]))
            elif w in talents:out.append('%s:%d'%(w,l[0][0])) # a talent gives the first rank of its own technique
        return ' '.join(sorted(out))
    everything=vm.table_from({t:1 for t in GIFTS.values()})
    for level in range(1,61):
        assert g.low.spells(level)==want(level),(level,g.low.spells(level),want(level))
        assert g.low.spells(level,None,everything)==want(level,(),GIFTS),level
    last={l[-1][0]:True for l in table.values()}
    assert g.low.spells(60,vm.table_from(last))==want(60,last)
    every={q[0]:True for l in table.values() for q in l}
    assert g.low.spells(60,vm.table_from(every))==''
    print('Ranks: the last one of each level for %d techniques and %d skills of a pet, the one before when it is not learned'%(sum(not w.startswith('pet.') for w in table),sum(w.startswith('pet.') for w in table)))

# Real pets whose skills say their family: the level, the ranged attack power of the master when he summoned it, Unleashed Fury and Focused
# Fire, the bonus of the family, the attack speed that it was tamed with, and its mean blow before the armor, from two hundred to a
# thousand blows each. Sixty-seven pets, from level 17 to level 53, are 0.5 % under the formula in 28,000 blows, each one 2.4 % away.
PETS=((19,340,0,0,-10,1,40.7),(20,289,0,0,7,1,52.3),(25,295,4,2,7,1,68.2),(30,268,3,2,7,1.54,49.9),(30,529,4,2,10,1.67,52.7),(31,484,0,0,-10,1,63.3),(32,526,5,2,-5,1,82.1),(33,383,5,2,10,1.54,61.8),(36,472,4,2,7,2,48.4),
 (39,380,5,2,7,1,105.0),(40,568,5,2,10,1.67,69.0),(42,684,0,0,2,1.54,66.9),(44,724,0,0,10,1.54,81.6),(45,881,4,2,-6,1.25,105.6),(47,713,3,2,10,1.33,114.1),(49,1092,5,2,10,1.33,130.2),(50,837,5,2,10,1.43,122.8))
# What an Arcane Shot takes from the mana of real Hunters without Efficiency.
ARCANE={13:29,15:35,17:41,19:47,20:50,22:57,25:67,28:79,30:85,32:94,35:103,40:122,45:140,49:153}
def measured(vm):
    """The numbers of real fights below level 60 (Warcraft Logs, since 5 December 2026) that these fights can give again."""
    g=vm.globals();low=g.low;M=g.DeltaSimProfiles;D=g.DeltaSimClasses.active.combat
    def fight(level,seconds=20,talents='',front=True,gear=(),**options):
        b=low.sheet(level,'Human',talents,level);b.gear[18]=2504 # any bow: its numbers come next
        for slot,id in gear:b.gear[slot]=id
        for k,v in options.items():b.options[k]=v
        d=low.settings(seconds,0,level,g.DeltaSimGrowth.creature(level));d.target.front=front or None
        p=M.build(b,d);assert not p.error,p.error
        return p
    def watch(p,fights=40,seed=3):return [(float(t),n,m,float(a)) for t,n,m,a in (x.split('|') for x in low.watch(p,fights,seed).split('\n'))]
    for level,cost in ARCANE.items():
        p=fight(level);known=D.known(p);assert abs(known.arcane.mana-cost)<=(level>=25),(level,known.arcane.mana,cost)
    # The blows of a pet.
    family={f.bonus:key for key,f in g.DeltaSimClasses.active.families.items() if key!='CoreHound'};off=[]
    for level,rap,fury,fire,bonus,speed,mean in PETS:
        p=fight(level,60,pet=family[bonus],petSpeed=speed);p.ap,p.rap=0,rap
        p.talents.unleashedFury,p.talents.focusedFire=fury,fire
        blows=[a for t,n,m,a in watch(p,12) if n=='Pet Attack'];off.append(st.mean(blows)/mean-1)
        assert len(blows)>300 and abs(off[-1])<.06,(level,rap,mean,st.mean(blows))
    assert abs(st.mean(off))<.02,st.mean(off)
    # A Multi-Shot does what a white shot of the same bow does, and an aimed one what its rank says: 10,800 and 1,700 real shots, without the
    # nine points more that WoWSims gives them.
    shots={}
    for options in (dict(multi=True),dict(noMulti=True)): # they share a cooldown
        p=fight(40,60,noArcane=True,noSting=True,**options);p.bow.speed,p.mana=2.8,1e5
        for t,n,m,a in watch(p,40):shots.setdefault(n,[]).append(a)
    white,many,aimed=(st.mean(shots[n]) for n in ('Auto Shot','Multi-Shot','Aimed Shot'))
    assert min(len(shots['Multi-Shot']),len(shots['Aimed Shot']))>200,{k:len(v) for k,v in shots.items()}
    assert abs(many-white)<.01*white and abs(aimed-white-115)<.01*white,(white,many,aimed)
    # What he shoots with, when neither his sheet nor his bags say it: what the shops of his level sell, and the quiver of most.
    for level,ammo,quiver in ((9,1.5,10),(10,3.5,10),(24,3.5,10),(25,7.5,10),(30,7.5,12),(39,7.5,12),(40,13,13),(59,13,13)):
        assert D.supplies(fight(level))==(ammo,quiver),(level,D.supplies(fight(level)))
    p=fight(40);p.shots=vm.table_from(dict(ammo=9.5,quiver=0));assert D.supplies(p)==(9.5,0)
    print('Real fights: the mana of an Arcane Shot at %d levels, the blows of %d pets %+.1f %% away, a Multi-Shot like a white one, what he shoots with'%(len(ARCANE),len(PETS),100*st.mean(off)))

def sides(vm):
    """The creature in front looks at the pet that holds it: his master meets its back, and it is the pet that it parries and blocks. Without
    a pet it looks at him. It never blocks a shot: none of 70,000 in real fights."""
    g=vm.globals();low=g.low;M=g.DeltaSimProfiles
    def fight(front,style,pet,**target):
        b=low.sheet(40,'Orc','',40);b.gear[18]=2504;b.gear[16]=13042
        for k,v in dict(style=style,pet=pet,cooldowns=False).items():b.options[k]=v
        d=low.settings(60,5,40,g.DeltaSimGrowth.creature(40));d.target.front=front or None
        for k,v in target.items():d.target[k]=v
        got=low.play(b,d,150,5);assert not isinstance(got,str),got
        return {n:(float(v),float(c)) for n,v,c in (x.split('|') for x in got[2].split(';'))}
    for style in ('mm','sv_melee'):
        front,back=fight(True,style,'Cat'),fight(None,style,'Cat')
        assert set(front)==set(back)
        for name in front:
            if name in ('Pet Attack','Claw','Bite'):assert .88<front[name][0]/back[name][0]<.98,(style,name,front[name],back[name])
            else:assert front[name]==back[name],(style,name,front[name],back[name])
    shooter=fight(True,'mm','PetNone');assert shooter==fight(None,'mm','PetNone')==fight(True,'mm','PetNone',block=500)
    front,back=fight(True,'sv_melee','PetNone'),fight(None,'sv_melee','PetNone')
    assert front['Auto Shot']==back['Auto Shot'] and .88<front['Main Hand'][0]/back['Main Hand'][0]<.98
    # A Growl every five seconds, fifteen of its focus: fewer claws.
    b=low.sheet(40,'Orc','',40);b.gear[18]=2504;b.options.pet='Cat';d=low.settings(60,5,40,g.DeltaSimGrowth.creature(40));d.target.front=True
    casts=[]
    for on in (None,True):
        b.options.growl=on;casts.append({n:float(c) for n,v,c in (x.split('|') for x in low.play(b,d,150,5)[2].split(';'))}['Claw'])
    assert .15<1-casts[1]/casts[0]<.35,casts
    print('Sides: the pet that holds the creature is parried and blocked, its master is not; nothing stops a shot; Growl takes %.0f %% of its claws'%(100-100*casts[1]/casts[0]))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--zip');ap.add_argument('--detail',action='store_true');ap.add_argument('--jit',type=int)
    a=ap.parse_args()
    if a.jit:gaps(load(True),a.jit,True);sys.exit()
    vm=load()
    bare(vm);ranks(vm);measured(vm);sides(vm);untouched(vm);storm(vm);gaps(vm,600,a.detail)
    print('low_hunter OK')
