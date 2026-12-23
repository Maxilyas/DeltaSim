"""A DPS before level 60? The study behind docs/AVANT-60.md. The addon gives none today.

fight.lua holds the smallest honest fight of a Rogue at any level, evidence.json every number that WoWSims measured on
characters below level 60 and that a simulation could redo. Neither is loaded by the addon.

    python tools/below60/study.py evidence            each measured number against the rule of the reference
    python tools/below60/study.py engine              the little fight against the engine of the addon, levels 20 to 60
    python tools/below60/study.py order 40            the pieces that the addon offers at this level: its order, and the one of the fights
    python tools/below60/study.py unknown 40          the same pieces when each thing that nobody measured moves
    python tools/below60/study.py weights 40          what a point of each statistic is worth in attack power
    options: --outfits N (4), --skip N (other outfits), --fights N (1000), --boss (a dungeon boss for a minute, from behind), --list, --plain (no piece with an
    effect: the fights only add what the addon says of it)

reference.py asks WoWSims itself for the same fights below level 60."""
import argparse,json,math,re,sys,time
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
ref=root/'.ref/forever'
sys.path[:0]=[str(root/'tools'),str(root/'tests')]

# ---- the rows of the spells
def spell_rows():
    """Every spell of the reference: points, points a level, levels, variance, share of the attack power."""
    src=(ref/'sim/core/spelldata/spells_auto_gen.go').read_text(encoding='utf8')
    head=re.compile(r'^\t\{ID: (\d+), Name: "([^"]*)"(?:, Rank: "([^"]*)")?(.*)$',re.M)
    marks=list(head.finditer(src))
    def num(key,text):
        m=re.search(r'\b'+key+r': (-?[\d.]+(?:e-?\d+)?)',text);return float(m.group(1)) if m else 0.
    rows={}
    for n,m in enumerate(marks):
        body=src[m.start():marks[n+1].start() if n+1<len(marks) else len(src)]
        effects={}
        for e in re.finditer(r'\{ID: \d+, SpellID: \d+,(.*)\},',body):
            t=e.group(1);effects[int(num('Index',t))]={k:num(v,t) for k,v in dict(base='BasePoints',gain='PPL',first='BaseLevel',last='MaxLevel',var='Variance',ap='APCoef',sp='SPCoef').items()}
        rows[int(m.group(1))]=dict(name=m.group(2),rank=m.group(3),level=int(num('SpellLevel',m.group(4))),effects=effects)
    return rows
def points(effect,level,base=None):
    """The points of a rank at a level: its own, then so many a level until the last one that it grows with (effect.go)."""
    top=min(level,effect['last']) if effect['last'] else level
    return (effect['base'] if base is None else base)+max(0,top-effect['first'])*effect['gain']

# ---- 1. the evidence
JUDGE={1:20187,2:20280,3:20281,4:20282,5:20283,6:20284,7:20285,8:20286}
def evidence(args):
    data=json.loads((here/'evidence.json').read_text(encoding='utf8'))
    spells=spell_rows()
    little=machine()
    F=little.globals().DeltaSimBelow60
    done,bad,shares={},[],{}
    for r in data['rows']:
        kind,ok,seen,rule=r['kind'],None,None,None
        if kind=='share':
            e=spells[r['spell']]['effects'][r.get('effect',0)]
            low,high=r['share'] if isinstance(r['share'],list) else (r['share'],)*2
            seen,rule='%g to %g'%(low,high),e['ap']
            # A share given alone was fitted with four digits at most.
            ok=low-5e-4<=e['ap']<=high+5e-4 and e['base']==r['base']
            shares.setdefault(re.split(r' \d',r['what'])[0]+(', tick' if r.get('effect') else ''),[]).append((r['levels'],(low+high)/2))
        elif kind=='amount':
            e=spells[r['spell']]['effects'][r.get('effect',0)]
            now=points(e,r.get('level',r['levels'][0]),r['base'])
            exact=(now+r.get('share',0)*r.get('ap',0)+r.get('coef',0)*r.get('sp',0))*r['mult']
            if 'mean' in r:rule,seen,ok=round(exact,2),r['mean'],abs(exact-r['mean'])<=r['within']
            else:
                side=exact*r.get('spread',0)
                rule,seen='%.2f to %.2f'%(exact-side,exact+side),r['seen']
                # What is logged is one of the two whole numbers around the exact one.
                ok=math.floor(exact-side)<=r['seen'][0] and r['seen'][1]<=math.ceil(exact+side)
        elif kind=='blow':
            rule,seen=round(F.blow(r['ap'],r['speed'])*r['mult'],2),r['mean'];ok=abs(rule-seen)<=r['within']
        elif kind=='armor':
            rule,seen=F.armorConstant(r['level']),r['constant'];ok=rule==seen and abs(r.get('ratio',1)-1)<=r.get('within',0)
        elif kind=='rage':
            rule,seen=r['speed']*r['factor'],r['seen'];ok=seen[0]-.05<=rule<=seen[1]+.05
        elif kind=='ppm':
            p=min(1,r['ppm']*r['speed']/60);n=r['hits'];share=r['procs']/n
            rule,seen='%.1f %%'%(100*p),'%.1f %%'%(100*share);ok=abs(share-p)<=3*math.sqrt(p*(1-p)/n)
            if 'item' in r:ok=ok and abs(little.globals().DeltaSimItems['items'][r['item']]['procs'][1]['ppm']-r['ppm'])<1e-9
        elif kind=='regen':
            s=r['spirit'];rule,seen=5*(s/4 if s<=50 else 6.25+s/8),r['five'];ok=seen<=rule<seen+1.3
        elif kind=='resist':
            rule,seen=8*r['level']+19,r['constant'];ok=abs(rule-seen)<=r['within']
        elif kind=='seal':
            e=spells[JUDGE[r['rank']]]['effects'][2]
            hand,part=(1.2,.12) if r['two'] else (.85-.17*max(0,2-r['speed']),.1)
            value=(points(e,r['level'])/100*r['speed']*hand+part*r['sp'])*(1+.03*r['seals'])
            if 'mean' in r:rule,seen,ok=round(value,2),r['mean'],abs(value/r['mean']-1)<=.03
            else:rule,seen,ok=round(value,2),r['seen'],r['seen'][0]-.5<=value<=r['seen'][1]+.5
        n=done.setdefault(kind,[0,0,[],set(),[]]);n[0]+=1;n[1]+=ok
        n[3].add(r['ev']);n[4]+=r['levels'] or []
        if isinstance(rule,float) and isinstance(seen,(int,float)) and kind!='regen':n[2].append(abs(100*(rule/seen-1)))
        if not ok:bad.append(r)
        if args.list or not ok:print('%-5s %s %-8s %-7s %s: rule %s, seen %s, n %s'%('ok' if ok else 'NO',r['ev'],r['cls'],'-'.join(map(str,r['levels'])),r['what'],rule,seen,r.get('n',r.get('hits'))))
    print('\nMeasured below level 60, against the rule of the reference:')
    for kind,(n,good,gaps,sheets,levels) in done.items():
        print('  %-7s %3d of %3d, levels %d to %d, %d sheets%s'%(kind,good,n,min(levels),max(levels),len(sheets),'; %d averages, %.2f %% away, %.2f %% at most'%(len(gaps),sum(gaps)/len(gaps),max(gaps)) if gaps else ''))
    print('The share of the attack power, rank after rank:')
    for name,list_ in sorted(shares.items()):print('  %-34s %s'%(name,'  '.join('%d-%d: %.4f'%(a,b,s) for (a,b),s in sorted(list_))))
    return not bad

# ---- 2. two machines: a fast one that fights, and the client with the pages of the addon
def machine():
    from lupa.luajit21 import LuaRuntime
    vm=LuaRuntime(unpack_returned_tuples=True)
    vm.execute('function GetLocale() return "enUS" end')
    for f in ('Language','Texts','TextsEN','Data','Items','Catalog','Sources','Areas','Presets','Gear','Armory','Character','Profiles','Rotation','Engine','Abilities','Extras'):
        vm.execute((root/'DeltaSim'/(f+'.lua')).read_text(encoding='utf8'),name=f)
    vm.execute('DeltaSimClasses=DeltaSimClasses or {active={key="ROGUE"},keys={"ROGUE"}}')
    vm.execute((here/'fight.lua').read_text(encoding='utf8'),name='fight.lua')
    vm.execute(LUA,name='study')
    return vm
LUA=r'''
local F,E,D=DeltaSimBelow60,DeltaSimEngine,DeltaSimData
-- Talents of who levels: the tree Combat from the top, then critical strikes. Blade Flurry and Adrenaline Rush are left out:
-- two and five minutes of waiting for a fight of twenty seconds.
ROAD={{"CoupDeGrace",3},{"EfficientStrikes",2},{"Precision",3},{"ImprovedSprint",2},{"Composure",2},{"Endurance",2},{"Deflection",1},{"Aggression",3},{"WeaponExpertise",2},
 {"DualWieldSpecialization",2},{"HackAndSlash",5},{"FlashOfSteel",5},{"Malice",5},{"Ruthlessness",3},{"ImprovedSliceAndDice",2},{"Lethality",2},{"LightningReflexes",5}}
function road(level)
 local left,t=math.max(0,level-9),{}
 for _,x in ipairs(ROAD) do local n=math.min(left,x[2]);if n>0 then t[x[1]]=n end;left=left-n end
 return t
end
ARMOR={}
for level,text in string.gmatch(CREATURES or "","(%d+)=(%d+)") do ARMOR[tonumber(level)]=tonumber(text) end
-- Two plain fights, one in each engine, for the same made-up character.
local combat={CoupDeGrace=3,EfficientStrikes=2,Precision=3,Composure=2,Aggression=3,DualWieldSpecialization=2,HackAndSlash=5,FlashOfSteel=5}
local dagger={PuncturingWounds=3,Opportunity=5,CoupDeGrace=3,Malice=5,Ruthlessness=3,ImprovedSliceAndDice=3,Lethality=2,RelentlessStrikes=5,VilePoisons=5,ImprovedPoisons=5}
function both(level,diff,duration,talents,snd,back,arms,n)
 local s,a,bare=F.bare(level)
 local size=(level/60)^1.5
 local agi,str=a+math.floor(120*size),s+math.floor(60*size)
 local ap=bare+agi+str+math.floor(150*size)
 local T=talents=="combat" and combat or talents=="dagger" and dagger or {}
 local agiCrit,base=agi*F.critPerAgi(level),1+(T.Malice or 0)+4
 local dps=6+34*(level/60)^1.3
 local function w(kind,speed,m) local x=dps*m*speed;return {type=kind,speed=speed,min=x*.7,max=x*1.3,skill=0} end
 local mh,oh=w("Sword",2.6,1),w("Sword",2.0,.9)
 if arms=="dagger" then mh,oh=w("Dagger",1.8,1),w("Dagger",1.5,.95) elseif arms=="mace" then mh,oh=w("Mace",2.7,1),w("Axe",2.2,.9) elseif arms=="one" then oh=nil end
 local ip=F.known("InstantPoison",level)
 local armor,hit=ARMOR[level+diff],(T.Precision or 0)+1
 local x=F.run({level=level,targetLevel=level+diff,armor=armor,duration=duration,ap=ap,crit=base+agiCrit,agiCrit=agiCrit,spellCrit=base,hit=hit,spellHit=hit,expertise=1,haste=1.02,
  mh=mh,oh=oh,poison={mh=ip,oh=ip},talents=T,snd=snd,builder=back and "bs" or "ss"},n,1)
 -- The engine of level 60 needs two loans: the armor constant of the level, and the known rank of Backstab for its last one.
 local points=D.ranks.Backstab.e[1]
 local last,constant=points[8],E.mech.armorConstant
 points[8],E.mech.armorConstant=points[F.known("Backstab",level)],F.armorConstant(level)
 local y=E.Run({level=level,agility=agi,ap=ap,crit=base+agiCrit,agiCrit=agiCrit,spellCrit=base,hit=hit,spellHit=hit,expertise=1,hasteMult=1.02,race="Human",mh=mh,oh=oh,talents=T,
  poisons=ip>0 and {mh={kind="IP",rank=ip},oh=oh and {kind="IP",rank=ip} or nil} or {},equipment={},enchants={},target={level=level+diff,armor=armor},duration=duration,durationVariation=0,
  options={useSnD=snd,useVanishGarrote=false,backstab=back}},n,2)
 points[8],E.mech.armorConstant=last,constant
 return x.dps,x.sd,y.dps,y.stdev
end
-- The profile of an outfit at a level, from the one that the addon builds for level 60: only the bare character changes.
function profile(p,level,boss)
 local s,a,bare=F.bare(level)
 local agi=p.agility-130+a
 local agiCrit=agi*F.critPerAgi(level)
 local ip=F.known("InstantPoison",level)
 local back=boss and p.mh.type=="Dagger"
 local target=boss and level+2 or level
 return {level=level,targetLevel=target,armor=ARMOR[target],front=not boss,duration=boss and 60 or 20,variation=boss and 10 or 5,
  ap=p.ap-310+bare+s+a,crit=p.crit-p.agiCrit+agiCrit,agiCrit=agiCrit,spellCrit=p.spellCrit,hit=p.hit,spellHit=p.spellHit,expertise=p.expertise,haste=p.haste,armorPen=p.armorPen,phys=p.phys,
  mh=p.mh,oh=p.oh,poison={mh=ip,oh=ip},talents=p.talents,snd=p.slice~=false,builder=back and "bs" or "ss"}
end
-- The damage a second of the effects of both weapons, as the addon knows it (tools/gear.py): they do not fight here.
local function extra(p) return (p.mh.proc or 0)+(p.oh and p.oh.proc or 0) end
-- Slice and Dice, or everything into Eviscerate: what serves this outfit better in this fight, as a player would find out.
function habit(p,level,boss,n)
 p.slice=true;local with=F.run(profile(p,level,boss),n,3).dps
 p.slice=false;local without=F.run(profile(p,level,boss),n,3).dps
 return with>=without
end
function fightAll(list,level,boss,n,seed)
 local rows,worn={},nil
 for j,p in ipairs(list) do
  local x=F.run(profile(p,level,boss),n,seed)
  if j==1 then worn=x;rows[1]={x.dps,0} else local gain,se=F.gain(worn,x);rows[j]={gain+extra(p)-extra(list[1]),se} end
  rows[j][3]=x.dps
 end
 return rows
end
'''
def fighters():
    vm=machine();return vm
def creatures():
    """Armor of a creature of each level, from the table of the addon."""
    text=(root/'DeltaSim/Gear.lua').read_text(encoding='utf8')
    block=text[text.index('DeltaSimCreatures={'):]
    return {int(a):int(b) for a,b in re.findall(r'\[(\d+)\]=\{health=\d+,armor=(\d+)',block)}
ROWS=[(60,3,180,'',True,False,'sword',4000),(60,3,180,'combat',True,False,'sword',4000),(60,3,180,'combat',False,False,'mace',4000),(60,3,180,'dagger',True,True,'dagger',4000),
 (60,0,20,'',True,False,'sword',20000),(60,0,60,'dagger',False,True,'dagger',10000),(60,2,20,'combat',True,False,'sword',20000),(20,0,20,'combat',True,False,'sword',20000),(20,0,20,'',False,False,'one',20000),
 (30,0,20,'combat',True,False,'sword',20000),(30,3,60,'combat',True,False,'mace',10000),(40,0,20,'combat',True,False,'sword',20000),(40,3,60,'combat',True,False,'sword',10000),
 (50,0,20,'dagger',True,True,'dagger',20000),(50,0,60,'combat',True,False,'mace',10000)]
def engine(args):
    vm=machine();setup(vm)
    total=worst=0
    for r in ROWS:
        a,sa,b,sb=vm.globals().both(*r)
        gap=100*(a/b-1);error=100*math.hypot(sa/a,sb/b)/r[-1]**.5
        total+=abs(gap);worst=max(worst,abs(gap))
        print('level %d against %d, %3d s, %-6s %-6s: %7.2f | %7.2f  %+.2f %% (chance: %.2f)'%(r[0],r[0]+r[1],r[2],r[6],r[3] or 'none',a,b,gap,error))
    print('The little fight against the engine of DeltaSim, same plain rules: %.2f %% on average, %.2f %% at most.'%(total/len(ROWS),worst))
    return worst<.5
def setup(vm):
    vm.execute('for level,text in string.gmatch(%s,"(%%d+)=(%%d+)") do ARMOR[tonumber(level)]=tonumber(text) end'%json.dumps(' '.join('%d=%d'%x for x in creatures().items())))
# ---- 3. the order of the addon against the order of the fights
# What the pages know: every piece that the page of a slot offers today, with what rises and what falls, and the profile that the
# addon would build with it. Then every other piece that could be worn, with the measure that sorts the workshop.
PAGES=r'''
local T=road(level)
local function sheet(gear)
 local b={race="Human",gear=gear,ench={},suffix={},talents=T,options={useSnD=true},buffs={},consumes={},stones={},poisons={}}
 local p=M.build(b,{duration=20})
 if not p.mh then return end
 local function arm(slot,w)
  local i=db.items[gear[slot]]
  return w and {type=w.type,speed=w.speed,min=w.min,max=w.max,skill=w.skill,proc=i and i.proc or 0} or nil
 end
 return {strength=p.strength,agility=p.agility,ap=p.ap,crit=p.crit,agiCrit=p.agiCrit,spellCrit=p.spellCrit,hit=p.hit,spellHit=p.spellHit,expertise=p.expertise,haste=p.hasteMult,armorPen=p.armorPen,
  phys=p.flatPhysicalDamage,mh=arm(16,p.mh),oh=arm(17,p.oh),talents=T,sta=p.stats.sta or 0}
end
local worn=S.live.gear
local rows={{profile=sheet(worn),slot=0}}
local function changed(slot,id)
 local b={gear=M.copy(worn),ench={},suffix={},stones={},poisons={},talents=T}
 if not M.canEquip(b.gear,slot,id) then return end
 b.gear[slot]=id
 if slot==16 and db.items[id].hand==4 then b.gear[17]=nil end
 return sheet(b.gear)
end
for _,slot in ipairs(M.slots) do
 if slot~=18 and slot~=13 and slot~=14 then
  local seen={}
  for _,one in ipairs(offered(slot)) do
   local v,id=one.value,one.row.item.id
   if not v.later and not seen[id] and not db.items[id].suffix then
    seen[id]=true
    local kill={effect=v.facts.list.effect}
    for _,f in ipairs(v.facts.list) do if f.key~="sta" and f.key~="hp" then kill[#kill+1]=f end end
    local up,down=W.balance(kill)
    local p=changed(slot,id)
    if p then rows[#rows+1]={slot=slot,id=id,name=db.items[id].name,gap=v.gap,kill=up-down,offered=true,profile=p,effect=db.items[id].effects and true or false} end
   end
  end
  if wide then
   local now=worn[slot] and W.measure(worn[slot],nil,slot) or 0
   for id,i in pairs(db.items) do
    local reach=W.reach(id)
    if not seen[id] and D.items[id] and i.ilvl and not i.suffix and reach and reach<=level and reach>=math.max(1,level-14) and M.fits(i,slot) and (not i.faction or i.faction==side) and id~=worn[slot] and (slot<16 or i.hand~=4) then
     local v=W.measure(id,nil,slot)
     if v>0 then
      local p=changed(slot,id)
      if p then rows[#rows+1]={slot=slot,id=id,name=i.name,gap=v-now,kill=v-now-(W.weights().sta or 0)*((i.stats or {}).sta or 0)/1.6,offered=false,profile=p,effect=i.effects and true or false} end
     end
    end
   end
  end
 end
end
return rows
'''
def plain(v):
    """A Lua table of the client as a Python value, to hand it to the machine that fights."""
    if hasattr(v,'items'):
        keys=list(v.keys())
        if keys and all(isinstance(k,int) for k in keys) and sorted(keys)==list(range(1,len(keys)+1)):return [plain(v[k]) for k in range(1,len(keys)+1)]
        return {k:plain(x) for k,x in v.items()}
    return v
def outfits(level,count,wide=False,skip=0):
    """Plausible outfits of a Rogue of this level (tools/advice.py), with every piece worth a fight."""
    import advice
    # The luck of advice.py has ten turns for a faction: here each number draws its own outfit.
    two='((n*7+5+(luck-1)*3)%10)/10'
    many='((math.sin(n*12.9898+luck*78.233)*43758.5453)%1)'
    assert two in advice.SETUP or many in advice.SETUP
    advice.SETUP=advice.SETUP.replace(two,many)
    out=[]
    # The talents of the fights are those that the addon reads: two of them change its order (types and talents, Path.lua).
    learned=machine().eval('DeltaSimCharacter.TalentString(road(%d))'%level)
    for n in range(skip,skip+count):
        vm=advice.session('ROGUE',None,level,'Horde' if n%2 else 'Alliance','',1+n,'en',talents=learned)
        g=vm.globals();g.wide=wide
        vm.execute(LUA.split('ARMOR={}')[0].replace('local F,E,D=DeltaSimBelow60,DeltaSimEngine,DeltaSimData',''))
        out.append(plain(vm.execute(PAGES)))
    assert len({json.dumps(rows[0],sort_keys=True) for rows in out})==count,'the same outfit twice'
    return out
def give(vm,v):
    if isinstance(v,dict):return vm.table_from({k:give(vm,x) for k,x in v.items() if x is not None})
    if isinstance(v,list):return vm.table_from([give(vm,x) for x in v])
    return v
def fight(vm,rows,args,seed=1):
    """DPS of the outfit, then what each piece adds to it: (gain, standard error), over the same luck."""
    g=vm.globals()
    if 'slice' not in rows[0]['profile']:
        slice=bool(g.habit(give(vm,rows[0]['profile']),args.level,args.boss,400))
        for r in rows:r['profile']['slice']=slice
    got=g.fightAll(give(vm,[r['profile'] for r in rows]),args.level,args.boss,args.fights,seed)
    got=[tuple(got[j+1][k] for k in (1,2)) for j in range(len(rows))]
    return got[0][0],got
# What a point is worth in points of attack power, alone, as `weights` found it at each level: a percent of critical strikes, of
# hit, of expertise and of speed, a point of damage a second of each hand, half a second more for the blows of the main hand.
TUNED={20:dict(crit=3.9,hit=3.,expertise=5.9,haste=1.6,mh=9.9,oh=2.6,slow=10.8),30:dict(crit=6.,hit=4.4,expertise=8.2,haste=2.4,mh=9.5,oh=3.6,slow=18.2),
 40:dict(crit=8.5,hit=5.9,expertise=11.4,haste=3.1,mh=9.,oh=4.,slow=23.7),50:dict(crit=11.6,hit=8.2,expertise=16.8,haste=3.8,mh=9.1,oh=3.8,slow=30.4)}
def tuned(p,level):
    """An outfit by its numbers alone, with these weights: what the addon could do today without a single fight."""
    w=TUNED[min(TUNED,key=lambda k:abs(k-level))]
    vm=tuned.vm
    crit=p['crit']-p['agiCrit']+(p['agility']-130)*vm.eval('DeltaSimBelow60').critPerAgi(level)
    v=p['ap']+w['crit']*crit+w['hit']*p['hit']+w['expertise']*p['expertise']+100*w['haste']*p['haste']+w['slow']*2*p['mh']['speed']
    for hand in ('mh','oh'):
        x=p.get(hand)
        if x:v+=w[hand]*((x['min']+x['max'])/2/x['speed']+x['proc'])
    return v
def order(args):
    vm=machine();setup(vm)
    level=args.level
    tuned.vm=vm
    total=dict(slots=0,same=0,close=0,loss=[],worst=(0,''),lower=0,offers=0,kill=0,killloss=[],tuned=0,tunedloss=[])
    pairs=agree=better=0
    base=[];places={}
    for n,rows in enumerate(outfits(level,args.outfits,skip=args.skip)):
        dps,gains=fight(vm,rows,args)
        base.append(dps)
        slots={}
        for r,(gain,se) in list(zip(rows,gains))[1:]:
            if not (args.plain and r['effect']):slots.setdefault(r['slot'],[]).append((r,100*gain/dps,100*se/dps))
        for slot,list_ in sorted(slots.items()):
            total['offers']+=len(list_);total['lower']+=sum(g<-2*e-.1 for _,g,e in list_)
            best=max(list_,key=lambda x:x[1])
            total['slots']+=1
            for r,_,_ in list_:r['tuned']=tuned(r['profile'],level)
            for key,loss,same in (('gap','loss','same'),('kill','killloss','kill'),('tuned','tunedloss','tuned')):
                first=max(list_,key=lambda x:x[0][key])
                lost=best[1]-first[1]
                total[loss].append(lost);total[same]+=first is best
                if key=='gap':
                    total['close']+=lost<.5
                    group=places.setdefault({16:'main hand',17:'off hand',18:'ranged'}.get(slot,'the others'),[0,0,[]]);group[0]+=1;group[1]+=lost<.5;group[2].append(lost)
                    if lost>total['worst'][0]:total['worst']=(lost,'slot %d, %s instead of %s'%(slot,first[0]['name'],best[0]['name']))
                    if args.list:print('  outfit %d slot %2d: first %-34s %+5.1f %%   best %-34s %+5.1f %% (chance %.1f)'%(n+1,slot,first[0]['name']+(' *' if first[0]['effect'] else ''),first[1],best[0]['name']+(' *' if best[0]['effect'] else ''),best[1],best[2]))
            for i,a in enumerate(list_):
                for b in list_[:i]:
                    if abs(a[1]-b[1])>2*math.hypot(a[2],b[2])+.1:pairs+=1;agree+=(a[1]>b[1])==(a[0]['gap']>b[0]['gap']);better+=(a[1]>b[1])==(a[0]['tuned']>b[0]['tuned'])
    n=total['slots']
    print('Level %d, %s: %d outfits, %.0f DPS on average, %d places, %d pieces offered.'%(level,'a dungeon boss for a minute, from behind' if args.boss else 'alone against a creature of the level, 15 to 25 s',args.outfits,sum(base)/len(base),n,total['offers']))
    print('  first piece the same as the fights: %d of %d; at most 0.5 %% of the DPS away: %d; lost on average %.2f %%, at most %.1f %% (%s)'%(total['same'],n,total['close'],sum(total['loss'])/n,total['worst'][0],total['worst'][1]))
    print('  by place, at most 0.5 % away, lost on average and at most: '+'; '.join('%s %d of %d, %.2f %%, %.1f %%'%(k,v[1],v[0],sum(v[2])/v[0],max(v[2])) for k,v in sorted(places.items())))
    print('  without Stamina in the balance: the same %d of %d, lost on average %.2f %%, at most %.1f %%'%(total['kill'],n,sum(total['killloss'])/n,max(total['killloss'])))
    print('  with the weights of these fights, still without a fight: the same %d of %d, lost on average %.2f %%, at most %.1f %%'%(total['tuned'],n,sum(total['tunedloss'])/n,max(total['tunedloss'])))
    print('  two pieces that the fights tell apart: the same order %.1f %% of %d times, %.1f %% with these weights; pieces offered that lower the DPS: %d'%(100*agree/pairs,pairs,100*better/pairs,total['lower']))
    return True
# ---- 4. what moves when a thing that nobody measured moves
# (what, how it is set in fight.lua or in the profile). First the rules that no sheet measures on a Rogue below level 60, then what
# the client says in the game and this study only supposes, then the creature and the habits.
MOVES=[('rule','Eviscerate takes no attack power on its first ranks','share=0'),('rule','Eviscerate takes 30 % more','share=1.3'),
 ('rule','the poison takes no attack power','poisonShare=0'),('rule','poison one blow in three','poison=.3'),
 ('rule','two weapons cost 24 % of the white blows, not 19','dual=24'),('rule','no glancing blow','glance=0'),('rule','four glancing blows in ten','glance=40'),
 ('rule','all of them at their lowest','share=0,poisonShare=0,poison=.15,dual=24,glance=40'),('rule','all of them at their highest','share=1.3,poisonShare=1.3,poison=.3,dual=17,glance=0'),
 # What would be left after half an hour of fights at that level: two points for the poison and for the blows missed, a quarter for the shares.
 ('counted','half an hour of fights counted, at the lowest','share=.75,poisonShare=.75,poison=.18,dual=21,glance=15'),('counted','the same, at the highest','share=1.25,poisonShare=1.25,poison=.22,dual=17,glance=5'),
 ('client','a fifth less critical strikes for a point of Agility','CRIT=.8'),('client','a fifth more','CRIT=1.2'),('client','a bare character 15 % weaker','BARE=.85'),
 ('client','ten points of weapon skill are missing, 0.1 % each','LACK=10'),('client','the same, 0.04 % each','LACK=10,skill=.04'),
 ('fight','a creature that casts: half of the armor','creature=.51'),('fight','an elite: half as much armor again','creature=1.5'),
 ('fight','from behind: no parry','BACK=1'),('fight','the other habit: Slice and Dice, or not','OTHER=1'),('fight','no poison','DRY=1'),('fight','a fight of ten seconds','TIME=10'),('fight','a fight of forty seconds','TIME=40')]
MOVE=r'''
local F=DeltaSimBelow60
WORLD={}
local plainProfile=profile
local critPerAgi,bare=F.critPerAgi,F.bare
local usual={};for k,v in pairs(F.unknown) do usual[k]=v end
function move(text)
 WORLD={}
 for k,v in pairs(usual) do F.unknown[k]=v end
 for k,v in string.gmatch(text or "","(%a+)=([%d%.]+)") do if usual[k] then F.unknown[k]=tonumber(v) else WORLD[k]=tonumber(v) end end
 F.critPerAgi=function(level) return critPerAgi(level)*(WORLD.CRIT or 1) end
 F.bare=function(level) local s,a,ap=bare(level);local k=WORLD.BARE or 1;return math.floor(s*k+.5),math.floor(a*k+.5),ap end
end
function profile(p,level,boss)
 local x=plainProfile(p,level,boss)
 if WORLD.BACK then x.front=false end
 if WORLD.OTHER then x.snd=not x.snd end
 if WORLD.DRY then x.poison={} end
 if WORLD.TIME then x.duration,x.variation=WORLD.TIME,WORLD.TIME/5 end
 if WORLD.LACK then for _,w in ipairs({x.mh,x.oh}) do local y={};for k,v in pairs(w) do y[k]=v end;y.skill=(y.skill or 0)-WORLD.LACK;if w==x.mh then x.mh=y else x.oh=y end end end
 return x
end
'''
def unknown(args):
    vm=machine();setup(vm);vm.execute(MOVE)
    level=args.level
    sheets=outfits(level,args.outfits)
    vm.globals().move('')
    usual=[fight(vm,rows,args) for rows in sheets]
    def places(rows,dps,gains):
        out={}
        for r,(gain,se) in list(zip(rows,gains))[1:]:out.setdefault(r['slot'],[]).append((r,100*gain/dps,100*se/dps))
        return out
    first=[places(rows,*got) for rows,got in zip(sheets,usual)]
    print('Level %d, %s, %d outfits, %.0f DPS. For each thing that moves: the total, how far a gain goes (points of the DPS), the first pieces that change and what the old choice then loses.'%(level,'boss' if args.boss else 'alone',args.outfits,sum(d for d,_ in usual)/len(usual)))
    for family,what,text in MOVES:
        vm.globals().move(text)
        total=[];gaps=[];rel=[];changed=places_=0;lost=[];flips=told=0
        for rows,(dps,gains),before in zip(sheets,usual,first):
            now,moved=fight(vm,rows,args)
            total.append(100*(now/dps-1))
            after=places(rows,now,moved)
            for slot,list_ in after.items():
                old=before[slot]
                for a,b in zip(old,list_):
                    gaps.append(abs(b[1]-a[1]))
                    if a[1]>1:rel.append(abs(b[1]/a[1]-1))
                chosen=max(range(len(old)),key=lambda j:old[j][1]);best=max(b[1] for b in list_)
                places_+=1;loss=best-list_[chosen][1];changed+=loss>.1;lost.append(loss)
                for i in range(len(old)):
                    for j in range(i):
                        if abs(old[i][1]-old[j][1])>.5:told+=1;flips+=(old[i][1]>old[j][1])!=(list_[i][1]>list_[j][1])
        gaps.sort();rel.sort()
        print('  %-7s %-58s total %+6.1f %%   gain: %.2f on average, %.2f for 19 in 20, %.1f at most; a gain of %+.0f %% at the median   other first piece %d of %d, losing %.2f at most   pairs over half a point that turn %d of %d'%(family,what,sum(total)/len(total),sum(gaps)/len(gaps),gaps[int(.95*len(gaps))],gaps[-1],100*rel[len(rel)//2] if rel else 0,changed,places_,max(lost),flips,told))
    return True
# ---- 5. what a point is worth
WEIGH=r'''
local F=DeltaSimBelow60
function weigh(p,level,boss,n)
 local base=profile(p,level,boss)
 local agi=F.critPerAgi(level)
 local function with(change) local q=profile(p,level,boss);change(q);return q end
 local function arm(w,f) local y={};for k,v in pairs(w) do y[k]=v end;f(y);return y end
 local size=8+level/2
 local worn=F.run(base,n,1)
 local function gain(change,points) local g,se=F.gain(worn,F.run(with(change),n,1));return g/points,se/points end
 local one,oneSE=gain(function(q) q.ap=q.ap+size end,size)
 local out={{"ap",1,oneSE/one,1}}
 local function put(name,g,se) out[#out+1]={name,g/one,se/one} end
 put("agi",gain(function(q) q.ap=q.ap+size;q.crit=q.crit+size*agi;q.agiCrit=q.agiCrit+size*agi end,size))
 put("mh",gain(function(q) q.mh=arm(q.mh,function(y) y.min=y.min+3*y.speed;y.max=y.max+3*y.speed end) end,3))
 if base.oh then put("oh",gain(function(q) q.oh=arm(q.oh,function(y) y.min=y.min+3*y.speed;y.max=y.max+3*y.speed end) end,3)) end
 put("crit",gain(function(q) q.crit=q.crit+3;q.spellCrit=q.spellCrit+3 end,3))
 put("hit",gain(function(q) q.hit=q.hit+2;q.spellHit=q.spellHit+2 end,2))
 put("exp",gain(function(q) q.expertise=q.expertise+2 end,2))
 put("speed",gain(function(q) q.haste=q.haste*1.03 end,3))
 -- The same damage a second in slower blows: half a second more, in points of attack power.
 put("slower mh",gain(function(q) q.mh=arm(q.mh,function(y) local k=(y.speed+.5)/y.speed;y.min,y.max,y.speed=y.min*k,y.max*k,y.speed+.5 end) end,1))
 if base.oh then put("slower oh",gain(function(q) q.oh=arm(q.oh,function(y) local k=(y.speed+.5)/y.speed;y.min,y.max,y.speed=y.min*k,y.max*k,y.speed+.5 end) end,1)) end
 return out,base.ap,(base.mh.min+base.mh.max)/2/base.mh.speed,worn.dps
end
'''
def weights(args):
    vm=machine();setup(vm);vm.execute(WEIGH)
    import advice
    level=args.level
    g=advice.session('ROGUE',None,level,'Alliance','',1,'en');g.execute('S,W=DeltaSim,DeltaSim.path')
    now={k:g.execute('return (W.weights())["%s"]'%k) for k in ('ap','agi','mh','oh','crit','hit','exp','speed')}
    sums={};info=[];info2=[]
    for rows in outfits(level,args.outfits):
        fight(vm,rows[:1],args)
        got,ap,dps,total=vm.globals().weigh(give(vm,rows[0]['profile']),level,args.boss,args.fights)
        info.append((ap,dps,total));info2.append(rows[0]['profile']['slice'])
        for x in got.values():sums.setdefault(x[1],[]).append(x[2])
    print('Level %d, %s: attack power %.0f, main hand %.1f a second, %.0f DPS, Slice and Dice for %d outfits of %d. In points of attack power, the fights then the addon today:'%(level,'boss' if args.boss else 'alone',*(sum(x[k] for x in info)/len(info) for k in range(3)),sum(info2),len(info2)))
    print('  '+'   '.join('%s %.2f%s'%(k,sum(v)/len(v),' (%.2f)'%now[k] if k in now and now[k] else '') for k,v in sums.items()))
    return True
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what',choices=['evidence','engine','order','unknown','weights']);ap.add_argument('level',type=int,nargs='?',default=40)
    ap.add_argument('--outfits',type=int,default=4);ap.add_argument('--skip',type=int,default=0);ap.add_argument('--fights',type=int,default=1000);ap.add_argument('--boss',action='store_true');ap.add_argument('--list',action='store_true');ap.add_argument('--plain',action='store_true')
    a=ap.parse_args()
    sys.exit(0 if globals()[a.what](a) else 1)
