"""Real tanks below level 60 beside what the beta gives them when they ask for their damage (docs/AVANT-60.md, « Les dégâts d’un tank »).

    python tools/below60/tanks.py WARRIOR                        each tank whose pages are kept: his DPS, that of our fights with two elites, then
                                                                 with as many enemies as he had. PALADIN, or DRUID for the bear
    python tools/below60/tanks.py WARRIOR --list                 what they press in a minute, and what each technique gives of their damage
    python tools/below60/tanks.py PALADIN --read 40 --limit 700  asks first for forty more of them, spread over the levels

The reports, the key and the pages are those of logs.py: « find » first. A tank is who has most of his points in the tree that protects, or
in that of the bear and casts Maul. Only stretches of ten seconds at least where he strikes count."""
import argparse,collections,statistics as st
import logs
import advice
ROLE={'WARRIOR':('tank',2),'PALADIN':('tank',1),'DRUID':('bear',1)}
MAUL={6807,6808,6809,8972,9745,9880,9881}
THORNS={467,782,1075,8914,9756,9910} # what a Druid does besides, and that our fight does not count
FIRST=1764892800000 # 5 December 2026: before it another version of the game, whose numbers are not those of today
FIGHT='''
S.beta.set(true);S.state.aim="damage";S.roles.sync();S.read(true);assert(DeltaSimFoe.on())
return function(count,hard,ways,power,sp,far)
 local b=M.copy(S.loot.baseline());b.at=S.live.level;for k,v in pairs(ways) do b.options[k]=v end
 b.lived=true;b.buffs=M.copy(b.buffs or {});for _,id in pairs(far) do b.buffs[DeltaSimAuras.world[id]]=id end -- what he got in the world (logs.py, world)
 local p=M.build(b,{duration=seconds,durationVariation=seconds*.3,target={level=foe,armor=DeltaSimGrowth.creature(foe),front=true,hard=hard,count=count>1 and count or nil}})
 if p.error then return p.error end
 if power then p.ap=power;if S.class.key=="WARRIOR" then p.buffs=p.buffs or {};p.buffs.battleShout=true end end -- his shout is in it already
 if sp and p.sp then p.sp=sp end
 return DeltaSimEngine.Run(p,400,5).dps
end'''
def tanks(kind):
    """Everyone of this class who levels as a tank, by level. His blows are not needed yet."""
    role,mine=ROLE[kind];names=logs.NAMES[kind]
    trees=[[q.split(':') for q in t.split()] for t in advice.session(kind,role,30).execute('local out={};for j,t in ipairs(DeltaSimData.talentTrees) do local q={};for i,v in ipairs(t.talents) do q[i]=v.key..":"..v.max end;out[j]=table.concat(q," ") end;return unpack(out)')]
    out=[]
    for code,x in logs.load('reports.json').items():
        if not x or x['at']<FIRST:continue
        zones={int(k):v for k,v in x['zones'].items()}
        for who in {e['who'] for e in x['low'] if e['spec']==logs.SPEC[kind]}:
            own=sorted((e for e in x['low'] if e['who']==who),key=lambda e:e['fight'])
            for e,after in zip(own,[e['fight'] for e in own[1:]]+[10**9]):
                got={names[str(i)]:r for i,r in e['talents'] if str(i) in names}
                talents='-'.join(''.join(str(min(int(m),got.get(k,0))) for k,m in t).rstrip('0') for t in trees)
                points=[sum(map(int,t)) for t in talents.split('-')]
                if 10<=e['level']<60 and points[mine]==max(points):
                    out.append(dict(e,code=code,at=x['at'],code_=talents,fights=[f for f in sorted(zones) if e['fight']<=f<after and zones[f]==e['zone']][:40]))
    return sorted(out,key=lambda e:(e['level'],e['code'],e['who']))
def ask(kind,n,limit):
    left=collections.defaultdict(list)
    for p in tanks(kind):
        if not logs.kept(p):left[p['level']//5].append(p)
    while n>0 and any(left.values()) and logs.spent<limit:
        for band in sorted(left):
            if not left[band] or n<=0:continue
            p=left[band].pop(len(left[band])//2);n-=1
            for what in ('DamageDone','Casts','Buffs','DamageTaken'):logs.events(p['code'],p['fights'],what,p['who'])
    print(round(logs.spent),'points spent this hour')
def stretches(blows,longest=5):
    out=[[]]
    for e in blows:
        if out[-1] and (e['timestamp']-out[-1][-1]['timestamp']>1000*longest or e['fight']!=out[-1][-1]['fight']):out.append([])
        out[-1].append(e)
    return [q for q in out if len(q)>=8 and q[-1]['timestamp']-q[0]['timestamp']>=10000]
def seen(kind):
    """Each tank whose pages are kept, his stretches, how long they are, and what he pressed in them."""
    weapons=logs.swings(kind,'bear' if kind=='DRUID' else 'tank')
    for p in tanks(kind):
        if not logs.kept(p):continue
        p=logs.level(p);p['pause']=logs.pause(max(weapons(p),default=0),3.5);runs=stretches([e for e in logs.blows(p) if e['abilityGameID'] not in logs.OTHERS|THORNS],p['pause'])
        seconds=sum(q[-1]['timestamp']-q[0]['timestamp'] for q in runs)/1000
        if seconds<60 or not 10<=p['level']<60:continue
        casts=[e for e in logs.events(p['code'],p['fights'],'Casts',p['who']) if e['type']=='cast' and any(q[0]['timestamp']<=e['timestamp']<=q[-1]['timestamp'] for q in runs)]
        if kind=='DRUID' and sum(e['abilityGameID'] in MAUL for e in casts)<seconds/30:continue
        yield p,runs,seconds,casts
def crowd(p,runs):
    """How many enemies at once, half a second after half a second: those that he strikes, and those that strike him when that page is kept."""
    taken=[]
    if (logs.store/logs.page(p['code'],p['fights'],'DamageTaken',p['who'])).exists():
        taken=[e for e in logs.events(p['code'],p['fights'],'DamageTaken',p['who']) if e.get('targetID')==p['who'] and e['abilityGameID']==1]
    out=collections.Counter()
    for q in runs:
        first,last,there=q[0]['timestamp'],q[-1]['timestamp'],{}
        for t,who in [(e['timestamp'],(e['targetID'],e.get('targetInstance'))) for e in q]+[(e['timestamp'],(e['sourceID'],e.get('sourceInstance'))) for e in taken if first<=e['timestamp']<=last]:
            x=there.setdefault(who,[t,t]);x[0]=min(x[0],t);x[1]=max(x[1],t)
        for t in range(first,last,500):out[max(1,min(5,sum(a-600<=t<=b+600 for a,b in there.values())))]+=1
    return out
def compare(kind):
    weapons=logs.swings(kind,'bear' if kind=='DRUID' else 'tank');creature={v:i+1 for i,v in enumerate(logs.creatures())};two,same,beside,told=[],[],collections.defaultdict(list),collections.Counter()
    print('level  foe  seconds  enemies  real  with two elites  as he was')
    for p,runs,seconds,casts in seen(kind):
        seconds=logs.acting(p,runs,p['pause']) # as the game times it (Review.lua)
        around=crowd(p,runs);every=sum(around.values());near=logs.foes([e for q in runs for e in q],creature);levels=[near[e['targetID']] for q in runs for e in q if e['targetID'] in near]
        worn=','.join('%d=%d'%(i+1,g[0]) for i,g in enumerate(p['gear']) if g[0] and i not in(3,18))
        vm=advice.session(kind,ROLE[kind][0],p['level'],'Alliance',worn,1,'en',p['code_']);g=vm.globals()
        g.foe=min(63,round(st.mean(levels)) if levels else p['level']);g.seconds=min(60,seconds/len(runs));fight=vm.execute(FIGHT)
        said=[e for e in casts if e.get('resourceActor')==1];power=sp=None
        if said:
            # The attack power of a log counts the weapon in his hand, or the paw of the bear.
            if kind=='DRUID':more=14*vm.eval('(function() local b=M.copy(S.loot.baseline());b.at=S.live.level;local p=M.build(b,S.beta.settings());return p.mh and (p.mh.min+p.mh.max)/2 or 0 end)()')/2.5
            else:
                low,high,dagger=vm.eval('(function() local i=DeltaSimCatalog.items[S.live.gear[16]] or {};return i.low or 1,i.high or 2,i.wt=="Dagger" end)()');more=int(14*(low+high)/2/(1.7 if dagger else 2.4))
            power=st.mean(e['attackPower'] for e in said)-more;sp=st.mean(e['spellPower'] for e in said) if kind=='PALADIN' else None
        ways=vm.table_from({'noConsecration':False,'noCrusader':True} if kind=='PALADIN' else {});hard=vm.eval('DeltaSimFoe.meets')(p['level'])['hard']
        had,sure=logs.world(p,runs,weapons(p));told[sure]+=1
        def fought(k):
            out=[(fight(k,hard,ways,power,sp,vm.table_from(ids)),n) for ids,n in had];wrong=[x for x,_ in out if isinstance(x,str)]
            return wrong[0] if wrong else sum(x*n for x,n in out)
        got=[fought(k) for k in (2,*around)]
        if any(isinstance(x,str) for x in got):print('%5d  %s'%(p['level'],[x for x in got if isinstance(x,str)][0]));continue
        real=sum(e['amount']+e.get('absorbed',0) for q in runs for e in q)/seconds;mine=sum(x*n for x,n in zip(got[1:],around.values()))/every
        two.append(real/got[0]);same.append(real/mine);beside[sum(n for ids,n in had if ids)>.5].append(real/got[0])
        print('%5d %4d %8.0f %8.1f %5.0f %16.2f %10.2f'%(p['level'],g.foe,seconds,sum(k*n for k,n in around.items())/every,real,two[-1],same[-1]),flush=True)
    for k,w in ((False,'nothing from the world'),(True,'a bonus of the world')):
        if len(beside[k])>3:print('%d with %s most of the time: %.2f in the middle'%(len(beside[k]),w,st.median(beside[k])))
    print('his pace or a pose says it for %d in %d'%(told[True],sum(told.values())))
    if len(two)>3:print('%d tanks, a quarter, half and three quarters below: %s of our two elites, %s of the same crowd'%(len(two),*(', '.join('%.2f'%x for x in st.quantiles(l,n=4)) for l in (two,same))))
def habits(kind):
    by={}
    for p,runs,seconds,casts in seen(kind):
        b=by.setdefault(p['level']//10*10,[0,0,collections.Counter(),collections.Counter()]);b[0]+=1;b[1]+=seconds;b[2].update(e['abilityGameID'] for e in casts)
        every=sum(e['amount'] for q in runs for e in q)
        for q in runs:
            for e in q:b[3][e['abilityGameID']]+=e['amount']/every
    for level,(n,seconds,pressed,dealt) in sorted(by.items()):
        print('%d to %d, %d tanks, %d s'%(level,level+9,n,seconds))
        print('  pressed in a minute  ',' '.join('%d:%.1f'%(k,60*v/seconds) for k,v in pressed.most_common(20)))
        print('  share of the damage  ',' '.join('%d:%.1f%%'%(k,100*v/n) for k,v in dealt.most_common(14)))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);ap.add_argument('kind',type=str.upper,choices=sorted(ROLE))
    ap.add_argument('--list',action='store_true');ap.add_argument('--read',type=int,default=0);ap.add_argument('--limit',type=float,default=700);a=ap.parse_args()
    if a.read:ask(a.kind,a.read,a.limit)
    (habits if a.list else compare)(a.kind)
