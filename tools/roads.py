"""How long an order of talents takes from level 10 to level 60, and whether another one is faster (docs/PROGRESSION.md, tools/gear_modules.py).

    python tools/roads.py                          the time of every way to level that is written by hand, two at a time (two gigabytes each)
    python tools/roads.py MAGE fire                one way: what each talent brings, then the best moves found
    python tools/roads.py WARRIOR arms --seconds 240 --fights 400 --free

A creature takes its health over the damage of the beta (20 seconds with the order of today), a walk of twelve seconds, and the water for
what the walk did not give back. Every level weighs as many creatures as it asks for. A move is kept when it is faster with that water
and without it: nobody knows how much a player drinks. A talent that these fights do not see, one that heals or that runs, comes no
later than its author put it; --free lifts that rule, for an order that nobody wrote.
LuaJIT when lupa has it: a search needs thousands of measures. The same numbers as the Lua of the game."""
import argparse,collections,os,re,sys,time
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)
for place in ('tests','tools'):
    if str(root/place) not in sys.path:sys.path.insert(0,str(root/place))
import modules,ui
try:
    from lupa.luajit21 import LuaRuntime
    modules.LuaRuntime=LuaRuntime
except ImportError:pass

WALK,FIGHT,DRINK=12,20,24
SPLIT=.0003 # what one more break in the order has to bring: five points of one talent read better than three and two

# The mana that a fight takes, counted where both engines pay and gain it. The addon itself does not need it.
plain=ui.read
def counted(path,*rest):
    text=plain(path,*rest)
    def put(old,new,times=1):
        nonlocal text
        assert text.count(old)>=times,(path,old);text=text.replace(old,new,times)
    if path.endswith('/CasterEngine.lua'):
        put('mana=mana-amount;paidAt=t','DeltaSimSpent=DeltaSimSpent+amount;mana=mana-amount;paidAt=t')
        put('  mana=mana+(elapsed*steady+count*flow*surge)*boost\n  if mana>full then mana=full end','  local was=mana\n  mana=mana+(elapsed*steady+count*flow*surge)*boost\n  if mana>full then mana=full end\n  DeltaSimSpent=DeltaSimSpent-(mana-was)')
        put('  mana=mana+amount\n  if mana>full then mana=full end','  local was=mana\n  mana=mana+amount\n  if mana>full then mana=full end\n  DeltaSimSpent=DeltaSimSpent-(mana-was)')
    elif path.endswith('/ManaEngine.lua'):
        put('  f.mana=mana<fullMana and mana or fullMana','  DeltaSimSpent=DeltaSimSpent-((mana<fullMana and mana or fullMana)-f.mana)\n  f.mana=mana<fullMana and mana or fullMana',2)
        put('  local mana=f.mana-amount\n  f.mana=mana','  DeltaSimSpent=DeltaSimSpent+amount\n  local mana=f.mana-amount\n  f.mana=mana')
    else:return text
    return 'DeltaSimSpent=0\n'+text

LUA='''
collectgarbage("setpause",120) -- fifty of these sessions live side by side
local H=S.companion
S.beta.set(true)
local function bag(keys) local t={};for k in keys:gmatch("%S+") do t[k]=(t[k] or 0)+1 end;return t end
function ways()
 local out={}
 for _,p in ipairs(S.class.roads or {}) do out[#out+1]=(p.role or "-").."|"..p.code.."|"..p.name end
 return table.concat(out,"\\n")
end
function order(code)
 local written
 for _,p in ipairs(S.class.roads or {}) do if p.code==code then written=p.order end end
 local out={};for i,s in ipairs(H.steps(DeltaSimCharacter.ParseTalentString(code),{},written)) do out[i]=s.talent.key end
 return table.concat(out," ")
end
function allowed(keys) return M.validTalents(bag(keys)) and true or false end
local base=M.copy(S.loot.baseline())
function measure(keys,n,seed)
 local z=M.copy(base);z.talents=bag(keys);z.needsTalents,z.fallback=nil,nil
 -- A talent alone is taken out of a tree that would not stand without it: what it brings, not what stands on it.
 local law=M.validTalents;M.validTalents=function() return true end
 local p=M.build(z,DeltaSimDB);M.validTalents=law;if p.error then error(p.error) end
 DeltaSimSpent=0
 return DeltaSimEngine.Run(p,n,seed).dps,(DeltaSimSpent or 0)/n,p.mana or p.maxMana or 0
end
'''
def world(token,role,level):
    import advice
    ui.read=counted
    try:vm=advice.session(token,role,level,'Alliance','',lang='fr')
    finally:ui.read=plain
    vm.execute(LUA,name='roads');vm.execute('collectgarbage()collectgarbage()');return vm

def short(order):
    out,count=[],collections.Counter()
    for i,k in enumerate(order):
        count[k]+=1
        if i+1==len(order) or order[i+1]!=k:out.append('%s=%d'%(k,count[k]))
    return ' '.join(out)
def creatures(level):
    """How many of them a level asks for, one after the other."""
    return 8*level+(0 if level<29 else {29:1,30:3,31:6}.get(level,5*(level-30)))

class Way:
    def __init__(self,token,role,code,fights,step=1):
        self.token,self.role,self.code,self.fights=token,role,code,fights
        self.levels=list(range(20 if role=='cat' else 10,60,step))
        self.vms={n:world(token,role,n) for n in self.levels}
        self.one=self.vms[self.levels[-1]]
        self.today=self.one.eval('order')(code).split()
        self.known,self.fine,self.health={},{},{}
        self.whole=self.both(self.today)
    @staticmethod
    def bag(keys):return tuple(sorted(collections.Counter(keys).items()))
    def raw(self,level,keys,n,seed):
        b=(level,n,seed,self.bag(keys))
        if b not in self.known:self.known[b]=tuple(self.vms[level].eval('measure')(' '.join(keys),n,seed))
        return self.known[b]
    def allowed(self,keys):
        b=self.bag(keys)
        if b not in self.fine:self.fine[b]=self.one.eval('allowed')(' '.join(keys))
        return self.fine[b]
    def valid(self,order,a=0,b=None):return all(self.allowed(order[:i]) for i in range(max(1,a),(b or len(order))+1))
    def creature(self,level,keys,n=None,seed=7):
        """Seconds for one of them, its water apart, and the damage a second."""
        n=n or self.fights
        dps,spent,full=self.raw(level,keys,n,seed)
        if (level,n,seed) not in self.health:self.health[level,n,seed]=FIGHT*self.raw(level,self.today[:level-9],n,seed)[0]
        kill=self.health[level,n,seed]/dps
        water=max(0,spent*kill/FIGHT-.018*full)/full*DRINK if full else 0 # seven seconds of rest in a walk
        return kill+WALK,water,dps
    def both(self,order,n=None,seed=7):
        wet=dry=0
        for level in self.levels:
            a,b,_=self.creature(level,order[:level-9],n,seed);wet+=creatures(level)*(a+b);dry+=creatures(level)*a
        return wet,dry
    def worth(self):
        """For each talent, the time that one of its points saves, where it counts the most."""
        out={}
        for k in dict.fromkeys(self.today):
            best=0
            for level in self.levels[2::6]+self.levels[-1:]:
                have=self.today[:level-9]
                if k not in have:continue
                a,b,_=self.creature(level,[x for x in have if x!=k]);c,d,_=self.creature(level,have)
                best=max(best,(a+b)/(c+d)-1,key=abs)
            out[k]=best/self.today.count(k)
        return out
    def cost(self,order):
        a,b=self.both(order);r=SPLIT*(1+sum(x!=y for x,y in zip(order,order[1:])))
        return a/self.whole[0]+r,b/self.whole[1]+r
    @staticmethod
    def moves(order):
        i=0
        while i<len(order):
            j=i
            while j<len(order) and order[j]==order[i]:j+=1
            for a,b in dict.fromkeys([(i,j)]+[(i,m) for m in range(i+1,j)]+[(m,j) for m in range(i+1,j)]):
                piece,rest=order[a:b],order[:a]+order[b:]
                for p in range(len(rest)+1):
                    if p!=a:yield rest[:p]+piece+rest[p:],min(a,p),max(b,p+len(piece))
            i=j
    def search(self,seconds,free,say=None):
        dull={k for k,v in self.worth().items() if abs(v)<.0012}
        place=collections.defaultdict(list)
        for i,k in enumerate(self.today):place[k].append(i)
        def polite(order):
            seen=collections.Counter()
            for i,k in enumerate(order):
                if k in dull and i>place[k][seen[k]]+1:return False
                seen[k]+=1
            return True
        order,now,end=self.today,self.cost(self.today),time.time()+seconds
        while time.time()<end:
            best=None
            for new,a,b in self.moves(order):
                if time.time()>end:break
                if not (free or polite(new)) or not self.valid(new,a,b):continue
                c=self.cost(new)
                if sum(c)<sum(now)-6e-4 and max(c[0]-now[0],c[1]-now[1])<1e-4 and (best is None or sum(c)<sum(best[0])):best=(c,new)
            if not best:break
            now,order=best
            if say:say(order)
        return order
    def against(self,order,n=3000,seed=99):
        """Per cent of the time that this order saves, water counted and not, on another draw."""
        a,b=self.both(self.today,n,seed),self.both(order,n,seed)
        return tuple(100*(1-y/x) for x,y in zip(a,b))

def report(token,role,code,fights=600,seconds=200,free=False,full=True):
    way=Way(token,None if role=='-' else role,code,fights)
    if full:print('One point saves: '+' '.join('%s %.2f%%'%(k,100*v) for k,v in sorted(way.worth().items(),key=lambda q:-q[1])))
    new=way.search(seconds,free)
    wet,dry=way.against(new)
    print('%s %s: the best order found saves %.2f %% of the time, %.2f %% without water'%(token,role,wet,dry))
    if new!=way.today:
        print('  today  '+short(way.today));print('  found  '+short(new))
        if full:print('  damage '+' '.join('%d:%+.1f%%'%(n,100*(way.creature(n,new[:n-9],3000,99)[2]/way.creature(n,way.today[:n-9],3000,99)[2]-1)) for n in way.levels[::5]+[59]))

FIGHTERS={'ROGUE':None,'HUNTER':None,'PALADIN':('retribution',),'WARRIOR':('arms','fury'),'MAGE':('frost','fire','arcane'),'WARLOCK':('affliction','demonology','destruction'),
    'PRIEST':('shadow','smite'),'SHAMAN':('elemental','enhancement'),'DRUID':('balance','cat')}
def ways(token):
    """The ways to level of a class that its fights can judge: role and code."""
    rows=[q.split('|') for q in world(token,None,40).eval('ways()').split('\n') if q]
    return [(role,code) for role,code,_ in rows if FIGHTERS[token] is None or role in FIGHTERS[token]]
if __name__=="__main__":
    ask=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument('token',nargs='?');ask.add_argument('role',nargs='?');ask.add_argument('--code');ask.add_argument('--fights',type=int,default=600)
    ask.add_argument('--seconds',type=int,default=200);ask.add_argument('--free',action='store_true')
    a=ask.parse_args()
    if a.token:
        for role,code in [(a.role or '-',a.code)] if a.code else ways(a.token):
            if not a.role or a.role==role:report(a.token,role,code,a.fights,a.seconds,a.free)
    else:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(2) as pool:
            list(pool.map(report,*zip(*[(token,role,code,600,200,False,False) for token in FIGHTERS for role,code in ways(token)])))
