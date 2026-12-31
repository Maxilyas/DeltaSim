"""The combat engine itself: chance, repeatability, speed, margins. See docs/MOTEUR.md.

python tests/engine.py                 every check, about a minute per class on a quiet machine
python tests/engine.py --class ROGUE   one class
python tests/engine.py --since <commit>   the unusual fights that changed since then, and the changed effects that each wears
python tests/engine.py --margins       the table of margins of docs/MOTEUR.md (several minutes)
python tests/engine.py --save          new prints of the reference fights, after a deliberate change of a mechanic"""
import hashlib,json,math,random,re,statistics as st,subprocess,sys,time
from pathlib import Path
from lupa.lua51 import LuaRuntime
import modules,ui
CLASSES=("ROGUE","HUNTER","PALADIN","MAGE","WARRIOR","PRIEST","SHAMAN","DRUID","WARLOCK","SHAMAN.enhancement","DRUID.cat","PRIEST.smite","WARRIOR.tank","PALADIN.tank","DRUID.tank","PRIEST.disc","PALADIN.holy","SHAMAN.restoration","DRUID.restoration")
ENGINE=("Rotation","Engine","Abilities","Extras","ManaEngine","HunterCombat","PaladinCombat","PaladinTank","CasterEngine","MageCombat","PriestCombat","Healers","PriestHeal","ShamanCombat","DruidCombat","DruidHeal","WarlockCombat","WarriorRotation","WarriorCombat","WarriorTank","Foe","ShamanProfiles","ShamanStrikes","DruidCatCombat","DruidBear")
PRINTS=Path("tests/engine_prints.json")
STAGES=(12,24,60,200,600,1000) # every length at which the addon can read one comparison

def source(name,commit=None):
    path=f"DeltaSim/{name}"
    if not commit:return ui.read(path)
    r=subprocess.run(["git","show",f"{commit}:{path}"],capture_output=True,check=True)
    return r.stdout.decode("utf-8-sig").replace("\r\n","\n")
def load(token,commit=None):
    """The addon of one class, from this folder or from a commit. "SHAMAN.enhancement": the second engine of the class."""
    token,_,way=token.partition(".")
    vm=LuaRuntime(unpack_returned_tuples=True)
    vm.execute(ui.read("tests/mock.lua"));vm.globals().token=token
    vm.execute('function UnitClass()return "Localized",token end')
    for f in source("DeltaSim.toc",commit).splitlines():
        if f.endswith(".lua"):vm.execute(source(f,commit),name=f)
    vm.execute(modules.PLACE%way);vm.globals().way=way
    vm.execute("E,M,S=DeltaSimEngine,DeltaSimProfiles,DeltaSim")
    vm.execute(ui.read("tests/engine_cases.lua"),name="tests/engine_cases.lua")
    vm.execute(LUA,name="tests/engine.py")
    return vm
LUA=r'''
local C=engineCases
local COUNTS={"casts","hits","crits","miss","dodge","glance","ticks"}
-- Everything a series gives, digit for digit. A technique that never happened is not part of it.
function print17(r)
 local out,names={},{}
 for i=1,#r.samples do out[i]=string.format("%.17g",r.samples[i]) end
 for name,a in pairs(r.abilities) do
  local seen=a.dmg~=0
  for _,k in ipairs(COUNTS) do seen=seen or (a[k] or 0)~=0 end
  if seen then names[#names+1]=name end
 end
 table.sort(names)
 for _,name in ipairs(names) do
  local a=r.abilities[name]
  local line={name,string.format("%.17g",a.dmg),string.format("%.17g",a.dps)}
  for _,k in ipairs(COUNTS) do line[#line+1]=string.format("%.17g",a[k] or 0) end
  out[#out+1]=table.concat(line," ")
 end
 -- What a tank or a healer measures beside the number of his fights.
 for _,word in ipairs(r.beside and {"hold","threat","damage","taken","spell","lasts"} or {}) do
  if r.beside[word] then out[#out+1]=word..string.format(" %.17g",r.beside[word].mean) end
 end
 return table.concat(out,"\n")
end
function finger(k,n) local p=C.random(k);return p and print17(E.Run(p,n,k)) end
-- What an unusual character wears and drinks, then the effects of the data as text, to compare two versions.
function wears(k)
 local p,out=C.random(k),{}
 if not p then return "" end
 for kind,list in pairs({items=p.equipment,enchants=p.enchants,consumes=p.stones}) do for _,id in pairs(list) do out[#out+1]=kind..":"..tostring(id) end end
 for id in pairs(p.consumes or {}) do out[#out+1]="consumes:"..id end
 for id,n in pairs(p.sets or {}) do out[#out+1]="sets:"..id..":"..n end
 return table.concat(out," ")
end
local function show(x)
 if type(x)~="table" then return tostring(x) end
 local out={}
 for k,v in pairs(x) do out[#out+1]=tostring(k).."="..show(v) end
 table.sort(out);return "{"..table.concat(out,",").."}"
end
function effects()
 local out={}
 for kind,list in pairs({items=DeltaSimItems.items,enchants=DeltaSimItems.enchants,sets=DeltaSimItems.sets,consumes=DeltaSimCatalog.consumes}) do
  for id,x in pairs(list) do out[#out+1]=kind..":"..id.."|"..show(x) end
 end
 return out
end
-- One series, however it is played.
function repeatable(k)
 local p=C.random(k)
 if not p then return end
 local whole=print17(E.Run(p,6,k))
 local acc={};E.Run(p,1,k,nil,nil,acc);E.Run(p,4,k,nil,nil,acc)
 local kept=M.copy(acc)
 assert(print17(E.Run(p,6,k,nil,nil,acc))==whole,"a resumed series differs")
 assert(print17(E.Run(p,6,k,nil,nil,kept))==whole,"a series resumed from a copy differs")
 -- Two series cut at every step and played in turns.
 local runs={}
 for j=1,2 do
  local q=M.copy(p)
  q.yieldFrame=function() coroutine.yield() end
  runs[j]=coroutine.create(function() return print17(E.Run(q,6,k)) end)
 end
 local answers={}
 while not (answers[1] and answers[2]) do
  for j=1,2 do if not answers[j] then
   local ok,value=coroutine.resume(runs[j]);assert(ok,value);answers[j]=value
  end end
 end
 assert(answers[1]==whole and answers[2]==whole,"a series cut over frames differs")
 -- An abandoned series leaves its accumulator as it was.
 acc={};E.Run(p,2,k,nil,nil,acc);kept=M.copy(acc)
 local q=M.copy(p);q.yieldFrame=function() coroutine.yield() end
 local drop=coroutine.create(function() E.Run(q,6,k,nil,nil,kept) end)
 for _=1,3 do coroutine.resume(drop) end
 assert(print17(E.Run(p,6,k,nil,nil,kept))==whole,"an abandoned series left a trace")
 -- Fight 5 alone. How long a tank holds comes from all of them: his threat then.
 local tank=p.options.aim and M.copy(p);if tank then tank.options.aim="threat" end
 local alone=E.Run(tank or p,5,k,nil,nil,{n=4,samples={},aside=tank and {taken={0,0,0,0},damage={0,0,0,0}} or p.heals and {spell={0,0,0,0},lasts={0,0,0,0}} or nil})
 local all=E.Run(tank or p,6,k)
 assert(alone.samples[5]==all.samples[5] and (not tank or alone.beside.taken.samples[5]==all.beside.taken.samples[5]),"a fight depends on the ones before it")
 return true
end
-- Where each stream is read. Fights run on a table that never keeps a stream, so that every access is seen.
function streams(k,n,seen)
 local p=C.random(k)
 if not p then return end
 local make=E.Streams
 E.Streams=function(seed)
  local R=make(seed)
  return setmetatable({},{__newindex=function(_,name,v) R[name]=v end,__index=function(_,name)
   -- The function that asks for the roll, past the helpers written on one line.
   local level=2
   local at=debug.getinfo(level,"S")
   while at.linedefined==at.lastlinedefined do level=level+1;at=debug.getinfo(level,"S") end
   seen[name]=seen[name] or {}
   seen[name][at.source:match('[%w_]+').."/"..at.linedefined]=true
   return R[name]
  end})
 end
 local ok,why=pcall(E.Run,p,n,k)
 E.Streams=make
 assert(ok,why)
end
function sites(from,to)
 local seen,out={},{}
 for k=from,to do streams(k,1,seen) end
 for name,places in pairs(seen) do
  local list={}
  for place in pairs(places) do list[#list+1]=place end
  table.sort(list);out[#out+1]=name.."|"..table.concat(list,",")
 end
 return table.concat(out,"\n")
end
-- The first rolls of every stream of one fight.
function luck(p,seed)
 local make,rolls=E.Streams,{}
 E.Streams=function(s)
  local R=make(s)
  return setmetatable({},{__index=function(_,name) return R[name] end,__newindex=function(_,name,v)
   R[name]=v;rolls[name]=rolls[name] or {};rolls[name][#rolls[name]+1]=v
  end})
 end
 E.Run(p,1,seed);E.Streams=make
 return rolls
end
-- Drawn numbers of `names`, `n` per stream, for the fights first+1 to first+fights.
function draws(names,n,first,fights)
 local out,c={},0
 for i=1,fights do
  local R=E.Streams(first+i)
  for _,name in ipairs(names) do for _=1,n do c=c+1;out[c]=E.roll(R,name) end end
 end
 return out
end
local function best(play,times)
 local least=math.huge
 for _=1,times do local t=os.clock();play();least=math.min(least,os.clock()-t) end
 return least
end
-- A piece of ordinary Lua work, to compare machines.
function yardstick()
 return best(function() local t={a=1,b=2};for i=1,200000 do t.a=t.b+i%7;t.b=math.max(t.a,3) end end,5)*1000
end
function cost(p,n)
 E.Run(p,2,1)
 local time=best(function() E.Run(p,n,1) end,4)-best(function() E.Run(p,1,1) end,4)
 collectgarbage();collectgarbage("stop")
 local a=collectgarbage("count");E.Run(p,2,1)
 local b=collectgarbage("count");E.Run(p,22,1)
 local c=collectgarbage("count");collectgarbage("restart")
 return time/(n-1)*1000,math.max(0,((c-b)-(b-a))/20)
end
function profile(index,raid,duration,count)
 local t=M.copy(M.target);if count>1 then t.count=count end
 return M.build(C.sheet(raid,index),{duration=duration,durationVariation=0,target=t})
end
-- Paired differences of the typical replacements of one sheet: lists of n numbers.
function differences(index,fight,n,seed)
 local set,raid=C.settings(C.fights[fight]),C.fights[fight].raid
 local ref=E.Run(M.build(C.sheet(raid,index),set),n,seed)
 local out={}
 for _,c in ipairs(C.replacements(index)) do
  local b=C.sheet(raid,index);c.apply(b)
  local r=E.Run(M.build(b,set),n,seed)
  local d={}
  for i=1,n do d[i]=r.samples[i]-ref.samples[i] end
  out[#out+1]={group=c.group,label=c.label,dps=r.dps,d=d,from=ref.samples}
 end
 return out,ref.dps,ref.stdev
end
-- Verdicts of two pieces without any real difference: the measured fights drawn again at random for every trial,
-- their differences less the mean, or (swap) with the two pieces exchanged at random. A trial is wrong when one of
-- its readings names a winner.
function falseVerdicts(row,stages,trials,state,swap)
 local d,from=row.d,row.from
 local mean,n=0,#d
 for i=1,n do mean=mean+d[i]/n end
 local a,b,wrong={},{},0
 for _=1,trials do
  for i=1,stages[#stages] do
   state=state*48271%2147483647
   local j=state%n+1
   a[i]=from[j]
   if swap then b[i]=a[i]+(state%2048<1024 and d[j] or -d[j]) else b[i]=a[i]+d[j]-mean end
  end
  local bad=false
  for _,s in ipairs(stages) do
   local delta,margin=S.pairedDiff(a,b,s)
   if math.abs(delta)>margin then bad=true end
  end
  if bad then wrong=wrong+1 end
 end
 return wrong/trials
end
'''
def chance(vm):
    """Uniform, and independent between streams, fights and seeds. No numpy: the tests run with Lupa alone."""
    names=["mh hit","mh damage","oh hit","oh damage","sinister hit","poison mh","20007mh mh","20007oh oh","Auto Shot","Auto Shot damage","look","a"]
    fights,n=3000,4
    draws=lambda first:list(vm.globals().draws(vm.table_from(names),n,first,fights).values())
    worst=0
    for first in (12345*7919,77*7919,0):
        x=draws(first);k=len(names)*n
        assert min(x)>0 and max(x)<1
        columns=[[ (v-.5)*math.sqrt(12) for v in x[j::k]] for j in range(k)]
        for j in range(k):
            boxes=[0]*16
            for v in x[j::k]:boxes[int(v*16)]+=1
            chi=sum((b-fights/16)**2 for b in boxes)/(fights/16)
            assert chi<50,(names[j//n],"is not uniform",chi) # 15 degrees of freedom: 1 in 100 000
        pairs=[(a,b,0) for a in range(k) for b in range(a)]+[(a,b,lag) for a in range(k) for b in range(0,k,5) for lag in (1,2)]
        for a,b,lag in pairs:
            z=sum(map(lambda p,q:p*q,columns[a][lag:],columns[b]))/math.sqrt(fights-lag)
            worst=max(worst,abs(z))
            assert abs(z)<5.6,(names[a//n],names[b//n],lag,"are correlated",z)
    print(f"streams: uniform, {3*len(pairs)} pairs of streams, rolls, neighbouring fights uncorrelated (largest {worst:.1f} standard errors)")
# Purposes that two places of the code share on purpose. Everything else belongs to one function.
SHARED={"look","sanctified","Holy Strike damage","poison damage mh","poison damage oh","first energy","duration","oil damage","initiative","reaction"}
CREATURE=re.compile(r"\d+ (hit|skill|burst)$") # one stream per loop of a summoned creature (Extras.lua)
def coverage(vm,token):
    for name in ENGINE:
        assert "random" not in "\n".join(l.split("--")[0] for l in source(name+".lua").split("\n")),name
    seen=dict(l.split("|") for l in vm.globals().sites(1,150).split("\n"))
    mixed={k:v for k,v in seen.items() if "," in v and k not in SHARED and not CREATURE.match(k)}
    assert not mixed,mixed
    print(f"{token} {len(seen)} streams read, each by one place of the code")
    # The same effect reads the same stream whatever else is worn, in another slot or another position of the lists.
    vm.execute("""
    local C,X=engineCases,engineCases.casts
    local worn,other=C.sheet(true,C.first),C.sheet(true,C.first)
    local id=token=="ROGUE" and 11815 or X and 22268 or 21180
    M.equip(worn,13,id);M.equip(worn,14,nil)
    M.equip(other,13,nil);M.equip(other,14,id)
    other.gear[11],other.gear[12]=other.gear[12],other.gear[11]
    other.gear[8]=nil;other.ench[8]=nil
    local set={duration=60,durationVariation=0}
    local a,b=luck(M.build(worn,set),5),luck(M.build(other,set),5)
    local n,same=0,0
    for name,list in pairs(a) do
     n=n+1
     if b[name] then for i=1,math.min(#list,#b[name]) do assert(list[i]==b[name][i],name) end;same=same+1 end
    end
    assert(same>=n-2,same.." of "..n)
    """)
def identity(vm,token,save):
    saved=json.loads(PRINTS.read_text()) if PRINTS.exists() else {}
    prints={}
    for k in range(1,301):
        text=vm.globals().finger(k,2)
        if text:prints[str(k)]=hashlib.sha1(text.encode()).hexdigest()[:12]
    if save:
        saved[token]=prints
        PRINTS.write_text(json.dumps(saved,indent=0,separators=(",",":"))+"\n");return
    wrong=[k for k in prints if saved[token].get(k)!=prints[k]]
    assert not wrong and prints.keys()==saved[token].keys(),(token,"fights changed",wrong[:10],len(wrong))
    print(token,len(prints),"unusual profiles give the recorded fights, digit for digit")
def since(vm,token,commit):
    """After a deliberate change of rule: which of the unusual fights moved, and what each wears whose data changed. A fight
    that moved without any such effect is a change of the engine itself."""
    old=load(token,commit);g,h=vm.globals(),old.globals()
    now,then=[dict(line.split("|",1) for line in x.effects().values()) for x in (g,h)]
    changed={k for k in now.keys()|then.keys() if now.get(k)!=then.get(k)}
    moved=[k for k in range(1,301) if g.finger(k,2)!=h.finger(k,2)];alone=0
    for k in moved:
        worn=[w for w in sorted(g.wears(k).split()) if ":".join(w.split(":")[:2]) in changed];alone+=not worn
        print("  ",k," ".join(worn) or "nothing whose data changed")
    print(token,len(moved),"unusual fights of 300 changed since",commit+",",alone,"without an effect whose data changed;",len(changed),"effects changed")
CASES=dict(ROGUE=[(3,"Combat"),(5,"Backstab"),(1,"Mutilate")],HUNTER=[(1,"Precision"),(3,"Beasts"),(7,"Melee"),(9,"Weave")],PALADIN=[(1,"Retribution"),(3,"Holy Shock")],WARRIOR=[(3,"Fury"),(5,"Fury, two hands"),(1,"Arms")],
 MAGE=[(1,"Arcane"),(3,"Arcane and Fire"),(5,"Fire"),(7,"Frostfire"),(9,"Frost")],PRIEST=[(1,"Shadow")],
 SHAMAN=[(1,"Elemental"),(3,"Shamanistic Focus")],DRUID=[(1,"Balance")],
 **{"SHAMAN.enhancement":[(5,"Enhancement")]},
 WARLOCK=[(1,"Wrack"),(3,"Shadow and Ruin"),(5,"Demonology, Fire"),(7,"Demonology, Shadow"),(9,"Destruction")])
CASES["PRIEST.smite"]=[(3,"Smite")]
CASES["DRUID.cat"]=[(3,"Cat"),(4,"Hybrid")] # the second engine of a class, by its key
CASES["PRIEST.disc"]=[("PRIEST.holy","Holy"),("PRIEST.disc","Discipline")] # who heals with the engine of who hurts, the one whose fights are the most alike first
CASES["PALADIN.holy"]=[("PALADIN.holy","Holy")]
CASES["SHAMAN.restoration"]=[("SHAMAN.riptide","Restoration")]
CASES["DRUID.restoration"]=[("DRUID.restoration","Restoration")]
CASES["WARRIOR.tank"]=[(7,"Protection"),(9,"Threat")] # the tank of an engine that strikes too
CASES["PALADIN.tank"]=[(6,"Protection"),(8,"Threat")]
CASES["DRUID.tank"]=[(5,"Bear"),(4,"Hybrid")] # the talents of the hybrid cat, played as a bear
def speed(vm,token):
    unit=vm.globals().yardstick()
    for index,label in CASES[token]:
        line=[]
        for d,count in ((15,1),(45,1),(180,1),(180,4)):
            ms,kb=vm.globals().cost(vm.globals().profile(index,d>15,d,count),max(4,1200//d))
            line.append(f"{d} s x{count} {ms:.2f} ms {kb:.1f} KB")
            # Loose on purpose: three times what is measured on a busy machine.
            assert ms<unit*(.02+.0045*d)*3,(token,label,d,ms,unit)
            assert kb<2,(token,label,"garbage",kb)
        print(f"  {label:18s}"," | ".join(line))
def honesty(vm,token):
    """At most about 5 % of false verdicts through every reading, and a leader's number that nothing flatters."""
    g=vm.globals()
    index=CASES[token][0][0]
    data,dps,sd=g.differences(index,1,1500,7)
    rows=[r for r in data.values() if st.pstdev(r.d.values())>1e-9]
    sample=rows[::max(1,len(rows)//10)]
    for swap,what in ((False,"their mean taken away"),(True,"the two pieces exchanged at random")):
        wrong=[g.falseVerdicts(r,vm.table_from(STAGES),2000,1000+i,swap) for i,r in enumerate(sample)]
        print(f"{token} false verdicts over {len(STAGES)} readings, {what}: {100*st.mean(wrong):.1f} % on average, {100*max(wrong):.1f} % at most ({len(sample)} replacements, 2 000 trials each)")
        # One piece may stand apart: Burst of Knowledge changes nothing nine times in ten for a Mage of the Arcane who fights alone, then a lot.
        assert st.mean(wrong)<.055 and sorted(wrong)[-2]<.08 and max(wrong)<.12,wrong
    leader(vm,token,rows,sd)
def leader(vm,token,rows,sd,first=12,trials=2000):
    d=[list(r.d.values()) for r in rows];truth=[st.mean(x) for x in d];n=len(d[0])
    rng=random.Random(5);same=fresh=0;gain=[0,0]
    for _ in range(trials):
        fights=rng.sample(range(n),first+60)
        few=[sum(x[i] for i in fights[:first])/first for x in d]
        j=max(range(len(d)),key=few.__getitem__)
        same+=sum(d[j][i] for i in fights[:60])/60-truth[j];fresh+=sum(d[j][i] for i in fights[first:])/60-truth[j]
        # The same pieces if none of them were worth anything.
        flat=[a-b for a,b in zip(few,truth)]
        j=max(range(len(d)),key=flat.__getitem__)
        for way,pick in enumerate((fights[:60],fights[first:])):
            x=[d[j][i]-truth[j] for i in pick];m=sum(x)/60
            gain[way]+=m>math.sqrt(2.66**2*sum((v-m)**2 for v in x)/60/59+2.25*sd*sd/3600)
    print(f"{token} best of {len(d)} pieces after {first} fights, over 60: {same/trials:+.2f} DPS from the fights that chose it, {fresh/trials:+.2f} from fresh ones; "
          f"a gain announced among worthless pieces {100*gain[0]/trials:.1f} % -> {100*gain[1]/trials:.1f} %")
    assert abs(fresh/trials)<.25*max(1,abs(same/trials)) and gain[1]/trials<.03
def margins(vm,token):
    pair=vm.globals().S.pairedDiff
    lengths=(8,12,24,40,60,100,200)
    print(token,"margin after",lengths,"fights, root mean square of the replacements")
    for index,label in CASES[token]:
        for f in (1,2,3):
            data,dps,sd=vm.globals().differences(index,f,200,77)
            groups={}
            for r in data.values():groups.setdefault(r.group,[]).append(st.stdev(r.d.values()))
            everything=math.sqrt(st.mean(x*x for v in groups.values() for x in v))
            # The margin that S.pairedDiff gives on average, over the slices of the 200 fights.
            size={}
            for n in lengths:
                squares=[]
                for r in data.values():
                    a=list(r["from"].values());b=[x+y for x,y in zip(a,r.d.values())]
                    for k in range(0,200-n+1,n):
                        squares.append(pair(vm.table_from(a[k:k+n]),vm.table_from(b[k:k+n]),n)[1]**2)
                size[n]=math.sqrt(st.mean(squares))
            print(f"  {label:12s} {vm.globals().engineCases.fights[f].name:22s} {dps:6.0f} DPS, one fight {sd:4.0f}, a difference {everything:5.1f}: "
                  +"  ".join(f"{size[n]:5.1f}" for n in lengths)+"   "+" ".join(f"{k} {st.mean(v):.1f}" for k,v in groups.items()),flush=True)
if __name__=="__main__":
    save="--save" in sys.argv
    only=[sys.argv[sys.argv.index("--class")+1]] if "--class" in sys.argv else CLASSES
    for token in only:
        start=time.time()
        vm=load(token)
        if save:identity(vm,token,True);continue
        if "--margins" in sys.argv:margins(vm,token);continue
        if "--since" in sys.argv:since(vm,token,sys.argv[sys.argv.index("--since")+1]);continue
        if token==only[0]:chance(vm)
        coverage(vm,token)
        done=sum(bool(vm.globals().repeatable(k)) for k in range(1,41))
        print(token,done,"profiles: resumed, cut over frames, interleaved, abandoned, alone: the same fights")
        identity(vm,token,False)
        speed(vm,token)
        honesty(vm,token)
        print(token,f"OK in {time.time()-start:.0f} s",flush=True)
