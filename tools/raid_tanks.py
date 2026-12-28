"""Real tanks of level 60 on the bosses of raids: what became of each blow, what was left of it, and what they dealt, beside the table of
Foe.lua and our own fights (docs/MOTEUR.md, « De vrais raids »).

    python tools/raid_tanks.py read 12 --limit 500   the blows of the bosses in the raids that tools/raids.py found, twelve fights of each
                                                     but every one of the two bosses who stand alone, then what those who hold these two deal
    python tools/raid_tanks.py rates                 misses, dodges, parries, blocks, critical and crushing blows, boss by boss, class by class
    python tools/raid_tanks.py left                  what is left of a landed blow against the formula: armor, stance, shield
    python tools/raid_tanks.py whole WARRIOR         how much of a blow of Ancient of Decay gets through, his techniques included. PALADIN, DRUID
    python tools/raid_tanks.py play WARRIOR          his damage and his rhythm beside the same fight, then the row of B.raid (Beta.lua)

The key, the pages and the limits are those of tools/below60/logs.py: nothing read leaves .ref/logs, and no name is ever asked for. Each blow
of a log says what lay on the tank and his armor of that moment. His people, his dish and the totems beside him are guessed from his
statistics and his health (raids.py)."""
import argparse,collections,math,random,statistics as st,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'tools'),str(root/'tests'),str(root/'tools/below60')]
import advice,logs,raids
ROLE={'WARRIOR':('tank',3),'PALADIN':('tank',2),'DRUID':('bear',2)} # his role, and the tree that holds most of his points
SPEC={v:k for k,v in logs.SPEC.items()}
DECAY=53344 # Ancient of Decay, whose blows are those of the boss of Foe.lua
WHIRL=53343 # a fifth of his blows miss whoever he strikes
T,SRC,TGT,TYPE,AMOUNT,RAW,BLOCKED,ABSORBED,ARMOR,LIFE,BUFFS=range(11)
FIELDS=('timestamp','sourceID','targetID','hitType','amount','unmitigatedAmount','blocked','absorbed','armor','maxHitPoints','buffs')
HIT={0:'miss',1:'hit',2:'crit',4:'block',7:'dodge',8:'parry',15:'crush'}
WAYS=('miss','dodge','parry','block','crit','crush','hit')
STATS=('strength','agility','stamina','intellect','spirit')
SHIELD,REDOUBT={2565:.75,1239570:.30,20925:.30,20927:.30,20928:.30},20128 # Shield Block, Holy Shield; Redoubt adds to it
QUICK={14893,15359,15363,16177,16236,16237} # Inspiration and Ancestral Fortitude
WALL={498,642,871,1020,12976,20594,22812} # what makes a blow no longer one of the table
CREED=1328551 # while it lies on him, Iron Creed is there too
def on(s):return {int(x) for x in (s[BUFFS] or '').split('.') if x}

# ---- the questions
def share(data,kind,tree,shape):
    return SPEC.get(data['spec'])==kind and raids.code(kind,data,shape)[1]==tree
def read(each,limit):
    kept,have=logs.load('raids60.json'),logs.load('blows60.json');n=collections.Counter(v['boss'] for v in have.values());pick=[]
    every=[(c,f) for c,r in kept.items() for f in r['kills'] if f['encounterID']>53000 and f['endTime']-f['startTime']>60000 and '%s/%d'%(c,f['id']) not in have]
    random.Random(5).shuffle(every)
    for c,f in every:
        if f['encounterID'] in raids.LONE or n[f['encounterID']]<each:n[f['encounterID']]+=1;pick.append((c,f))
    pick.sort(key=lambda q:q[1]['encounterID'] not in raids.LONE)
    for k in range(0,len(pick),8):
        if logs.spent>limit:break
        part=pick[k:k+8]
        d=logs.ask('{'+''.join('r%d:reportData{report(code:"%s"){a:events(fightIDs:[%d],dataType:DamageTaken,abilityID:1,limit:10000,includeResources:true){data} b:events(fightIDs:[%d],dataType:CombatantInfo,limit:100){data}}}'%(j,c,f['id'],f['id']) for j,(c,f) in enumerate(part))+' rateLimitData{pointsSpentThisHour}}')
        for j,(c,f) in enumerate(part):
            r=(d.get('r%d'%j) or {}).get('report')
            if not r:continue
            e=[x for x in r['a']['data'] if x['type']=='damage'];tanks={t for t,m in collections.Counter(x['targetID'] for x in e).items() if m>=8}
            have['%s/%d'%(c,f['id'])]={'boss':f['encounterID'],'start':f['startTime'],'seconds':(f['endTime']-f['startTime'])/1000,'blows':[[x.get(w) for w in FIELDS] for x in e if x['targetID'] in tanks],
                'who':[dict({w:i.get(w) for w in (*STATS,'armor')},who=i['sourceID'],spec=i['specID'],talents=[[t['id'],t['rank']] for t in i.get('talentTree') or []],gear=[[g['id'],g.get('permanentEnchant'),g.get('temporaryEnchant')] for g in i['gear']],
                    auras=[a['ability'] for a in i.get('auras') or []]) for i in r['b']['data'] if i['sourceID'] in tanks]}
        logs.save('blows60.json',have)
    print(len(have),'fights,',sum(len(v['blows']) for v in have.values()),'blows;',round(logs.spent),'points spent')
    dealt=logs.load('dealt60.json')
    for kind in ROLE:
        todo=[q for q in holders(kind) if q['name'] not in dealt]
        for k in range(0,len(todo),6):
            if logs.spent>limit:break
            part=todo[k:k+6]
            d=logs.ask('{'+''.join('%s%d:reportData{report(code:"%s"){events(fightIDs:[%s],sourceID:%s,dataType:%s,limit:10000){data}}}'%(w[0],j,*q['name'].split('/'),w) for j,q in enumerate(part) for w in ('DamageDone','Casts'))+' rateLimitData{pointsSpentThisHour}}')
            for j,q in enumerate(part):
                get=lambda w:(((d.get(w+str(j)) or {}).get('report') or {}).get('events') or {}).get('data') or []
                dealt[q['name']]={'hits':[[e['timestamp'],e['abilityGameID'],e['amount']+(e.get('absorbed') or 0),e['targetID']] for e in get('D') if e['type']=='damage'],'casts':[[e['timestamp'],e['abilityGameID'],1 if e['type']=='cast' else 0] for e in get('C') if e['sourceID']==q['who']['who']]}
            logs.save('dealt60.json',dealt)
        print(kind,sum(q['name'] in dealt for q in holders(kind)),'of',len(holders(kind)),'who hold the boss;',round(logs.spent),'points spent')

# ---- who was struck
def tanks(kind,bosses=None):
    """Each tank of a fight whose first striker gives nine blows in ten, with that one's blows on him. The smallest ones are not his."""
    tree=ROLE[kind][1];shape=raids.trees(advice.session(kind,ROLE[kind][0],60));out=[]
    for key,v in logs.load('blows60.json').items():
        if bosses and v['boss'] not in bosses or not v['blows']:continue
        first,most=collections.Counter(s[SRC] for s in v['blows']).most_common(1)[0]
        if most<.85*len(v['blows']):continue
        usual=st.median([s[RAW] for s in v['blows'] if s[RAW] and s[SRC]==first] or [0])
        mine=[s for s in v['blows'] if s[SRC]==first and HIT.get(s[TYPE]) and not(s[RAW] and s[RAW]<.5*usual)]
        for w in v['who']:
            his=[s for s in mine if s[TGT]==w['who']]
            if his and share(w,kind,tree,shape):out.append(dict(name='%s/%d'%(key,w['who']),boss=v['boss'],start=v['start'],seconds=v['seconds'],who=w,blows=his,part=len(his)/len(mine)))
    return out
def holders(kind):
    """Who takes four blows in five of one of the two bosses who stand alone, nearly from one end to the other: one fight of each report."""
    out={}
    for q in tanks(kind,raids.LONE):
        if q['part']>=.8 and q['blows'][-1][T]-q['blows'][0][T]>700*q['seconds']:out.setdefault((q['name'].split('/')[0],q['who']['who']),q)
    return sorted(out.values(),key=lambda q:random.Random(q['name']).random())
SHEET='''
local F=DeltaSimFoe
CAP,COUNT=nil,0
do
 local sheet,fight=F.sheet,F.fight
 function F.sheet(p,own) CAP=sheet(p,own);return CAP end
 -- How many blows our fights give him: his parries bring the next one sooner, Thunder Clap keeps it away.
 function F.fight(x,f)
  local g={};for k,v in pairs(f) do g[k]=v end
  function g.roll(name,...) if name=="foe hit" then COUNT=COUNT+1 end return f.roll(name,...) end
  return fight(x,g)
 end
end
local function sheet(seconds,more)
 local target={level=63,armor=3731,sunder=true,curseOfRecklessness=true,insectSwarm=false}
 for k,v in pairs(more or {}) do target[k]=v end
 return M.build(B,{duration=seconds,durationVariation=0,target=target})
end
function races() return table.concat(M.races," ") end
function table_()
 local p=sheet(180);if p.error then return p.error end
 p.options.aim="hold";DeltaSimEngine.Prepare(p)
 local x=CAP
 return {miss=x.miss,dodge=x.dodge,parry=x.parry,block=x.block,crit=x.crit,crush=x.crush,armor=x.worn+x.firm,taken=x.taken,value=math.floor(math.max(0,.05*x.strength-1)+x.blockValue*x.times),life=p.maxHealth,
  strength=p.strength or -1,agility=p.agility or -1,stamina=p.stamina or -1,intellect=p.intellect or -1,spirit=p.spirit or -1}
end
function passes(seconds,inspired,n)
 local p=sheet(seconds,{vindication=true,inspired=inspired});if p.error then return p.error end
 p.options.aim="hold";COUNT=0
 local taken=DeltaSimEngine.Run(p,n,3).beside.taken.mean
 return taken*seconds*n/(COUNT*(CAP.low+CAP.span/2))
end
function strikes(seconds,whole,n)
 if whole then M.prepareRaid(B,true) end
 local more={curseOfElements=true,giftOfArthas=true,zone=16587};if whole then for k,v in pairs(F.group) do more[k]=v end end
 local p=sheet(seconds,more);if p.error then return p.error end
 p.options.aim="damage"
 local r,t=DeltaSimEngine.Run(p,n,5),{}
 for name,a in pairs(r.abilities) do t[#t+1]=name.."|"..a.casts.."|"..a.dps end
 return r.dps,table.concat(t,";")
end
function lend(aura,potion) if aura then B.buffs.devotionAura=true end;if potion then B.consumes[13455]=true end end
'''
def dresser(kind):
    """Puts on what a tank wore and had on him, and gives his row of the table: his people are those whose statistics, then whose health, are his."""
    role=ROLE[kind][0];vm=advice.session(kind,role,60,'Alliance','16=17182');vm.execute(raids.PLAY.replace('local B,meals','B,meals=nil,nil'));vm.execute('S.roles.choose("%s")'%role);vm.execute(SHEET);g=vm.globals();table=vm.table_from;shape=raids.trees(vm)
    peoples=g.races().split()
    def dress(q,used=(),windfury=False):
        w=q['who'];code=raids.code(kind,w,shape)[0];here=[(i+1,x) for i,x in enumerate(w['gear']) if x[0] and i not in(3,18)];real=[w[k] for k in STATS];life=st.median([s[LIFE] for s in q['blows'] if s[LIFE]] or [0])
        def wear(race):
            g.wear(code,table({i:x[0] for i,x in here}),table({i:x[1] for i,x in here if x[1]}),table({a:True for a in w['auras']}))
            if g.closest(table([race]),table(real)):return
            g.ready(table({i:x[2] for i,x in here if x[2]}),table({s:True for s in used}),table({}),windfury,raids.DISH in w['auras'])
            x=g.table_();return None if isinstance(x,str) else dict(x)
        best=None
        for race in peoples:
            x=wear(race)
            if x:
                off=round(sum(abs(x[k]-v) for k,v in zip(STATS,real) if x[k]>=0)),round(abs(x['life']/life-1),3) if life else 0
                if not best or off<best[0]:best=off,race
        return wear(best[1]) if best else None
    return dress,g

# ---- the table
def tall():
    """The bosses three levels above him: only those crush."""
    n=collections.defaultdict(collections.Counter)
    for v in logs.load('blows60.json').values():n[v['boss']].update(HIT.get(s[TYPE]) for s in v['blows'])
    return {b for b,c in n.items() if c['crush']>.02*sum(c.values())}
def chances(x,s):
    """Each way out of this blow, on one roll as in Foe.lua, with the shield of that moment."""
    b=on(s);block=x['block']+(max([v for i,v in SHIELD.items() if i in b] or [0])+(.30 if REDOUBT in b else 0) if x['block'] else 0);left,out=1,{}
    for w,v in (('miss',x['miss']),('dodge',x['dodge']),('parry',x['parry']),('block',block),('crit',x['crit']),('crush',x['crush'])):out[w]=min(left,v);left-=out[w]
    out['hit']=left;return out
def rates():
    got={};high=tall()
    for kind in ROLE:
        dress,_=dresser(kind)
        for q in tanks(kind,high):
            x=dress(q)
            if not x:continue
            for s in q['blows']:
                way=HIT[s[TYPE]];mine=chances(x,s)
                for key in (('boss',q['boss']),*([('class',kind),('class','all')] if q['boss'] not in (DECAY,WHIRL) else [])):
                    r=got.setdefault(key,[0]+[collections.Counter() for _ in range(3)]);r[0]+=1;r[1][way]+=1
                    for w,v in mine.items():r[2][w]+=v;r[3][w]+=v*(1-v)
    print('real / ours in a hundred blows, then how many times the luck of so many blows. Ours have no Insect Swarm, which makes two more miss')
    for key,(n,real,ours,luck) in sorted(got.items(),key=str):
        print('%-6s %-8s %6d  '%(*key,n)+'  '.join('%s %.1f / %.1f (%+.1f)'%(w,100*real[w]/n,100*ours[w]/n,(real[w]-ours[w])/max(1,luck[w])**.5) for w in WAYS))
def left():
    high=tall()-{WHIRL}
    for kind in ROLE:
        dress,_=dresser(kind);by,shield=collections.defaultdict(list),[]
        for q in tanks(kind,high):
            x=dress(q)
            if not x:continue
            creed=1-.02*dict(((logs.NAMES[kind].get(str(i)),n) for i,n in q['who']['talents'])).get('ironCreed',0)
            for s in q['blows']:
                if not s[RAW] or s[ARMOR] is None or on(s)&WALL:continue
                real=(s[AMOUNT] or 0)+(s[ABSORBED] or 0)+(s[BLOCKED] or 0)
                if not real:continue
                mine=s[RAW]*max(.25,1-s[ARMOR]/(s[ARMOR]+5755))*x['taken']*(creed if CREED in on(s) else 1)*{'crush':1.5,'crit':2}.get(HIT[s[TYPE]],1)
                by[HIT[s[TYPE]]].append(real/mine)
                if s[BLOCKED] and real>s[BLOCKED]+1:shield.append((s[BLOCKED],x['value']))
        for way,l in by.items():print('%-8s %-6s %6d blows: %.3f of the formula in the middle, %d in 100 within one per cent'%(kind,way,len(l),st.median(l),100*sum(abs(v-1)<.01 for v in l)/len(l)))
        if shield:print('%-8s a shield stops %.0f points, ours %.0f'%(kind,*(st.mean(v[i] for v in shield) for i in (0,1))))
def whole(kind):
    dress,g=dresser(kind);out=[]
    for q in tanks(kind,(DECAY,)):
        his=[s for s in q['blows'] if not on(s)&WALL];landed=[s for s in his if s[RAW]]
        if len(his)<12 or not landed:continue
        x=dress(q)
        if not x:continue
        # The aura of a Paladin is in his armor and often not in the log, a potion too.
        more=round(q['who']['armor']-x['armor']);g.lend(any(abs(more-v)<=2 for v in (735,2735)),any(abs(more-v)<=2 for v in (2000,2735)))
        mine=g.passes(180,sum(bool(on(s)&QUICK) for s in his)/len(his),60)
        if not isinstance(mine,str):out.append((len(his),sum((s[AMOUNT] or 0)+(s[ABSORBED] or 0) for s in landed)/(st.mean(s[RAW] for s in landed)*len(his)),mine))
    def mean(l,i):return sum(o[0]*o[i] for o in l)/sum(o[0] for o in l)
    out.sort(key=lambda o:o[2]);third=len(out)//3
    print('%s: %d tanks, %d blows, %.3f of a blow gets through, %.3f in our fights'%(kind,len(out),sum(o[0] for o in out),mean(out,1),mean(out,2)))
    for name,l in (('least',out[:third]),('in between',out[third:-third]),('most',out[-third:])):print('  those who should let the %s through: %.3f, ours %.3f'%(name,mean(l,1),mean(l,2)))
def play(kind):
    dress,g=dresser(kind);dealt=logs.load('dealt60.json');without=collections.Counter();out=[]
    for q in holders(kind):
        v=dealt.get(q['name'])
        if not v:continue
        by=collections.Counter();times=[h[0] for h in v['hits']]
        for h in v['hits']:by[h[3]]+=h[2]
        total=sum(by.values())
        if not total or max(by.values())<.9*total:without['several targets']+=1;continue
        if max(times)-min(times)<800*q['seconds']:without['dead, or late']+=1;continue
        if not dress(q,[s for _,s,done in v['casts'] if done],any(h[1] in raids.WINDFURY for h in v['hits'])):without['no sheet']+=1;continue
        mine,raid=g.strikes(q['seconds'],False,120),g.strikes(q['seconds'],True,120)
        if isinstance(mine,str) or isinstance(raid,str):without[str(mine)]+=1;continue
        out.append((total/q['seconds'],mine[0],raid[0],[(h[1],h[2]/q['seconds']) for h in v['hits']],[(s,60/q['seconds']) for _,s,done in v['casts'] if done],[(a,float(c)*60/q['seconds'],float(d)) for a,c,d in (z.split('|') for z in mine[1].split(';'))]))
    print(kind,len(out),'fights; left out',dict(without))
    row=[len(out)]
    for i,name in ((1,'with what he had'),(2,'with a whole raid')):
        l=[o[0]/o[i] for o in out];row+=[round(x,2) for x in st.quantiles(l,n=4)];print('  %-18s quarter %.2f, half %.2f, three quarters %.2f'%(name,*st.quantiles(l,n=4)))
    print('  tank={'+','.join(('%g'%x).replace('0.','.') if x<1 else '%g'%x for x in row)+'}')
    def table(name,i,at=1):
        n=collections.Counter()
        for o in out:
            for z in o[i]:n[z[0]]+=z[at]/len(out)
        print('  %-24s'%name,'  '.join('%s %.1f'%q for q in n.most_common(14)))
    table('damage a second, real',3);table('ours',5,2);table('pressed in a minute, real',4);table('ours',5)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);sub=ap.add_subparsers(dest='what',required=True)
    p=sub.add_parser('read');p.add_argument('each',type=int);p.add_argument('--limit',type=float,default=500);sub.add_parser('rates');sub.add_parser('left')
    for w in ('whole','play'):sub.add_parser(w).add_argument('kind',type=str.upper,choices=list(ROLE))
    a=ap.parse_args()
    if a.what=='read':read(a.each,a.limit)
    elif a.what in('rates','left'):globals()[a.what]()
    else:globals()[a.what](a.kind)
