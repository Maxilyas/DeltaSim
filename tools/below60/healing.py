"""Real healers below level 60 in whole dungeons: where their mana comes from, when it runs out, and what one point of each statistic is worth to
them (docs/AVANT-60.md). The numbers of DeltaSim/Dungeon.lua come from here.

    python tools/below60/logs.py find 100 --since 2026-12-05     who levels there? One question for all the tools of this folder
    python tools/below60/healing.py read PALADIN                 the whole dungeons of those who heal: their casts, their heals, their mana
    python tools/below60/healing.py                              what was read, asking for nothing; --save for tests/low_healer.py

Three answers that owe nothing to each other:
  replay     each of these dungeons again, cast by cast: what one more point would have left him when his mana ran low, and spared him of the
             pauses that he took for it.
  account    all the mana that he paid in the dungeon, and where it came from. One point of Intellect is fifteen more of it: once for the poorest
             reading, each time that his bar is full again for the richest.
  addon      what Dungeon.lua says of the same character.
In points of healing: 2 for Intellect, one point of it is worth two of healing. The key is the one of logs.py, and no name is asked for."""
import argparse,collections,json,re,statistics as st,sys,time
import logs,spells
import low_healer,modules
KINDS=('PRIEST','DRUID','SHAMAN','PALADIN')
FAMILY={'PRIEST':6,'DRUID':7,'SHAMAN':11,'PALADIN':10}
KEYS=('int','spi','mp5','heal','paid')
# The talents that DeltaSim/Dungeon.lua reads.
COUNTED=set('mentalStrength heartOfTheWild divineIntellect livingSpirit spiritualGuidance bloom holyPower illumination meditation reflection mindfulness reverence'.split())
BLOOM,GLOBE=1328622,408511
# The share of what Spirit gives that goes on after a spell, by the points of a talent.
KEEPS={'meditation':(.17,.33,.5),'reflection':(.17,.33,.5),'mindfulness':(.17,.33,.5),'reverence':(.15,.3)}
def heals():
    """Every rank of every heal: its class, name, level, last level, price, then what it gives, points and share of the healing power."""
    out={}
    for block in re.split(r'\n\t(?=\{ID: \d+, Name:)',(logs.root/'.ref/forever/sim/core/spelldata/spells_auto_gen.go').read_text(encoding='utf-8'))[1:]:
        head=block.split('\n',1)[0]
        def of(word,text=head):m=re.search(r'\b'+word+r': (-?[\d.]+)',text);return float(m[1]) if m else 0
        kind=next((k for k,n in FAMILY.items() if n==of('Family')),None);price=re.search(r'\{Cost: (\d+)',block);base=ppl=coef=0
        if not kind or not price or not re.search(r'Rank: "Rank \d+"',head):continue
        for e in re.findall(r'\n\t\t\t(\{ID:[^\n]*)',block):
            tick='A_PERIODIC_HEAL' in e
            if not tick and 'E_HEAL' not in e and 'A_SCHOOL_ABSORB' not in e:continue
            n=round(of('DurationMs')/of('PeriodMs',e)) if tick and of('PeriodMs',e) and of('DurationMs') else 1
            base+=n*of('BasePoints',e);ppl+=n*of('PPL',e);coef+=n*of('SPCoef',e)
        if coef:out[int(of('ID'))]=dict(kind=kind,name=re.search(r'Name: "([^"]+)"',head)[1],level=int(of('SpellLevel')),last=int(of('MaxLevel')) or 99,price=int(price[1]),base=base,ppl=ppl,coef=coef)
    return out
H=heals()
def adds(q,power,level):
    """What one point of healing adds to this heal, as a share of it. A low rank keeps a part of its share only (EV-0243)."""
    coef=q['coef']*min(1,max(.1,(32+q['last']-level)/20));return coef/(q['base']+q['ppl']*max(0,min(q['last'],level)-q['level'])+coef*power)

# ---- the questions
def pause(limit):
    while True:
        r=logs.ask('{rateLimitData{pointsSpentThisHour pointsResetIn}}')['rateLimitData']
        if r['pointsSpentThisHour']<limit:return
        time.sleep(min(600,r['pointsResetIn']+5))
def people(kind):
    """Like logs.people, the Paladins who do not strike included."""
    out=[]
    for code,x in logs.load('reports.json').items():
        zones={int(k):v for k,v in (x or {}).get('zones',{}).items()}
        for who in sorted({e['who'] for e in (x or {}).get('low',()) if e['spec']==logs.SPEC[kind]}):
            mine=sorted((e for e in x['low'] if e['who']==who),key=lambda e:e['fight'])
            for k,e in enumerate(mine):
                after=mine[k+1]['fight'] if k+1<len(mine) else 10**9
                out.append(dict(e,code=code,fights=[f for f in sorted(zones) if e['fight']<=f<after and zones[f]==e['zone']][:40]))
    return out
def there(p,kind):return (logs.store/logs.page(p['code'],p['fights'],kind,p['who'])).exists()
def read(a):
    """A whole dungeon is one fight of the report, cut into its pulls. Who healed in it: forty healing spells on somebody else."""
    D=logs.load('dungeons.json');ids=','.join(str(i) for i,q in H.items() if q['kind']==a.kind)
    for p in people(a.kind):
        d=D.setdefault(p['code'],{})
        if not d:
            pause(a.limit)
            r=logs.ask('query($c:String!){reportData{report(code:$c){fights(translate:false){id startTime endTime encounterID friendlyPlayers dungeonPulls{startTime endTime}}}} rateLimitData{pointsSpentThisHour}}',c=p['code'])['reportData']['report']
            for f in (r or {}).get('fights') or []:
                if f['encounterID'] and f['endTime']-f['startTime']>4e5 and 2<=len(f['friendlyPlayers'] or [])<=6:d[str(f['id'])]=[[q['startTime'],q['endTime']] for q in f['dungeonPulls'] or []]
            d['read']=True;logs.save('dungeons.json',D)
        runs=[i for i in p['fights'] if d.get(str(i))]
        if not runs or there(p,'Resources'):continue
        key='heals %s'%a.kind
        if key not in d:
            pause(a.limit);n=collections.Counter()
            for e in logs.ask('query($c:String!,$f:[Int]){reportData{report(code:$c){events(fightIDs:$f,dataType:Casts,filterExpression:"ability.id in (%s)",limit:10000){data}}} rateLimitData{pointsSpentThisHour}}'%ids,c=p['code'],f=[int(i) for i in d if i.isdigit()])['reportData']['report']['events']['data']:
                if e['type']=='cast' and e.get('targetID')!=e.get('sourceID'):n['%d/%d'%(e['sourceID'],e['fight'])]+=1
            d[key]=n;logs.save('dungeons.json',D)
        if max(d[key].get('%d/%d'%(p['who'],i),0) for i in runs)<40:continue
        for kind in ('Casts','Healing','Resources'):pause(a.limit);logs.events(p['code'],p['fights'],kind,p['who'])
        print(a.kind,p['level'],round(logs.spent),'points spent this hour',flush=True)

# ---- one dungeon
class Kind:
    """The addon of a class, its talents by their number in a log, and the level of who casts these ranks."""
    def __init__(self,kind):
        self.kind,self.vm=kind,modules.load(kind);self.vm.execute(low_healer.MINE);g=self.vm.globals();self.items,self.enchants,self.need=g.DeltaSimCatalog['items'],g.DeltaSimCatalog.enchants,g.DeltaSimLevels
        by=collections.defaultdict(list)
        for i,q in H.items():
            if q['kind']==kind:by[q['name']].append((i,q['level']))
        self.rungs=[sorted(l,key=lambda x:x[1]) for l in by.values() if len(l)>1]
    level=spells.Class.level
    def wears(self,p):
        """What his pieces and their enchants give. A suffix is not in a log."""
        g=collections.Counter()
        for i,charm in p['gear']:
            for row in (self.items[i] if i else None,self.enchants[charm] if i and charm else None):
                for k,v in dict(row.stats or {}).items() if row else ():g[k]+=v if isinstance(v,(int,float)) else 0
        return g
def dungeons(kinds):
    """One row for each whole dungeon of each healer."""
    D=logs.load('dungeons.json')
    for kind in kinds:
        K=Kind(kind)
        for p in people(kind):
            runs=[i for i in p['fights'] if (D.get(p['code']) or {}).get(str(i))]
            if not runs or not all(there(p,w) for w in ('Casts','Healing','Resources')):continue
            p=dict(p,level=K.level(p));t={logs.NAMES[kind][str(i)]:n for i,n in p['talents'] if str(i) in logs.NAMES[kind]}
            wears=K.wears(p);v=lambda w:t.get(w,0);one=v('heartOfTheWild')+v('divineIntellect')
            naked=K.vm.eval('DeltaSimGrowth.bare("Human",%d)'%p['level']);ghost,luck=naked.spi,K.vm.eval('DeltaSimGrowth.intellect(%d)'%p['level'])
            x=dict(kind=kind,level=p['level'],who=p['code']+str(p['who']),mind=1+.03*v('mentalStrength')+.02*one,soul=1+.05*v('livingSpirit'),guide=.05*v('spiritualGuidance')+.65*v('bloom'),
             keep=max([0]+[l[t[w]-1] for w,l in KEEPS.items() if t.get(w)]),bonus=.5*(1+.1*v('holyPower')),back=.14*v('illumination'))
            x['talents']={w:n for w,n in t.items() if w in COUNTED};x['stats']={w:n for w,n in wears.items() if w in('int','spi','heal','mp5','cr','mana')};x['luck']=.01*luck*x['mind'];spirit=(ghost+wears['spi'])*x['soul'];x['per']=(.25 if spirit<50 else .125)*x['soul'];x['breath']=.25*min(50,spirit)+.125*max(0,spirit-50);x['mp5']=wears['mp5']/5
            x['power']=wears['heal']+x['guide']*spirit;x['addon']=K.vm.globals().mine(p['level'],K.vm.table_from(t),K.vm.table_from({k:n for k,n in wears.items()}))
            casts,flows=spells.casts(p),logs.events(p['code'],p['fights'],'Resources',p['who'])
            for i in runs:
                line=[(e['timestamp']/1000,q['amount'],q['max'],q.get('cost') or 0,H.get(e['abilityGameID'])) for e in casts if e['fight']==i and e['type']=='cast' and e.get('resourceActor')==1 for q in e.get('classResources') or [] if q['type']==0]
                if sum(q is not None and q['kind']==kind and c>0 for _,_,_,c,q in line)<40:continue
                got=[(e['timestamp']/1000,e['abilityGameID'],max(0,e.get('resourceChange',0)-(e.get('waste') or 0))) for e in flows if e['fight']==i and e['type']=='resourcechange' and e.get('resourceChangeType')==0 and e.get('targetID')==p['who']]
                yield dict(x,line=line,got=got,pulls=[(a/1000-1.5,b/1000+.5) for a,b in D[p['code']][str(i)]])
def replay(x,high):
    """gone: what one more point would have left him, on average over the moments of a fight when less than a fifth of his mana is left, beside what
    one point of healing would have added to the heals that he had paid since he was full. rests: the same over the stretches where he stopped for
    his mana. high: after a pause he is back as high as he was, whatever he had spared; otherwise he drinks as long as he did."""
    none=lambda:dict.fromkeys(KEYS,0.)
    line,lost=x['line'],none();lost['int']=15*x['mind'];stretch,rests,gone=none(),none(),[];waits,before,at=0,None,line[0][0];healed=paid=0
    one=x['luck']*(x['bonus']+x['back'])
    for t,mana,full,price,q in line:
        gap=t-at;still=max(0,gap-5) if before is not None else 0;at=t
        add=dict(int=sum(.02*15*x['mind'] for when,spell,_ in x['got'] if spell==GLOBE and t-gap<when<=t),spi=x['per']*(still+x['keep']*(gap-still)),mp5=gap/5)
        # A pause for his mana: six seconds and more, and it comes back faster than he breathes.
        if before is not None and gap>=6 and (mana-before)/gap>1.6*(x['breath']+x['mp5']) and mana-before>.08*full:
            waits+=1
            if high:lost,add=none(),{};lost['int']=15*x['mind']*mana/full
        for k,v in add.items():lost[k]+=v;stretch[k]+=v
        if mana>=.985*full:
            if waits:
                for k in KEYS:rests[k]+=stretch[k]
            stretch,waits,lost=none(),0,none();lost['int']=15*x['mind']
        if mana-price<.2*full and any(a<=t<=b for a,b in x['pulls']):gone.append(dict(lost))
        if q and q['kind']==x['kind'] and price:
            f=adds(q,x['power'],x['level'])*price;healed+=f;paid+=price
            for d in (lost,stretch):d['heal']+=f;d['paid']+=price;d['int']+=one*price;d['spi']+=x['guide']*f
        before=mana-price
    if waits:
        for k in KEYS:rests[k]+=stretch[k]
    return {k:st.mean(d[k] for d in gone) for k in KEYS} if gone else None,rests if rests['heal'] else None,healed/paid,paid
def account(x):
    """All that he paid, and where it came from: what he had, his Spirit as far as his bar had room for it, his pieces, and what came faster."""
    line=x['line'];a=collections.Counter(paid=sum(q[3] for q in line),start=line[0][1]-line[-1][1]+line[-1][3],full=1);high=True
    for (t,mana,full,price,_),(u,then,_,_,_) in zip(line,line[1:]):
        gap=u-t;still=max(0,gap-5);rise=max(0,then-mana+price);spirit=x['breath']*(still+x['keep']*(gap-still));pieces=x['mp5']*gap
        room=min(1,rise/max(.01,spirit+pieces));a['spirit']+=room*spirit;a['pieces']+=room*pieces;a['faster']+=rise-room*(spirit+pieces);a['seconds']+=room*gap;a['still']+=room*still
        if then>=.95*full and not high:a['full']+=1;high=True
        if then<.8*full:high=False
    for _,spell,n in x['got']:a[spell]+=n
    return a

# ---- what they say together
STATS=('int','spi','mp5')
def rows(kinds):
    out=[];seen=set()
    for x in dungeons(kinds):
        # Two players of a group can each send their own report of the same dungeon.
        same=(x['kind'],*(q[1:4] for q in x['line'][:40]))
        if same in seen:continue
        seen.add(same)
        r=dict(kind=x['kind'],level=x['level'],who=x['who'],talents=x['talents'],stats=x['stats']);mana=x['addon'][0];line=x['line']
        low,rests,f,paid=replay(x,False);high,_,_,_=replay(x,True);a=account(x)
        # The habits, in bars of the mana that the addon works out for his outfit.
        def habits(d,bars,each,still):
            seconds=5*d['mp5'];s=(d['spi']-x['guide']*d['heal'])/x['per'];r[bars]=d['paid']/mana;r[each]=seconds*mana/d['paid'];r[still]=(s-x['keep']*seconds)/(1-x['keep'])/max(1,seconds)
        if low and low['paid']>.05*mana and low['mp5']:habits(low,'bars','each','still')
        if high and high['paid']>.05*mana and high['mp5']:habits(high,'bars, back as high','each, back as high','still, back as high')
        if rests:habits(rests,'run, where he stopped','long','calm')
        r.update({'run':paid/mana,'power adds, beside the addon':f/(x['addon'][1]/10),'his bar, beside the addon':line[0][2]/mana})
        for j,w in enumerate(STATS):
            r['gone %s, addon'%w]=x['addon'][3*j+6]/x['addon'][3];r['rests %s, addon'%w]=x['addon'][3*j+5]/x['addon'][2];r['danger %s, addon'%w]=x['addon'][3*j+4]/x['addon'][1]
            if low:r['gone %s, replay'%w]=low[w]/low['heal'];r['gone %s, replay as high'%w]=high[w]/high['heal']
            if rests:r['rests %s, replay'%w]=(rests[w]+(15*x['mind'] if w=='int' else 0))/rests['heal']
        share=paid/a['paid']*f*a['paid'];crit=x['luck']*(x['bonus']+x['back'])*paid
        r['gone int, account']=(15*x['mind']*a['full']+crit)/share;r['rests int, account']=(15*x['mind']+crit)/share
        r['rests spi, account']=x['per']*(a['still']+x['keep']*(a['seconds']-a['still']))/share+x['guide'];r['rests mp5, account']=a['seconds']/5/share
        # Intellect half-way: a danger is a matter of size four times in five, of mana the fifth, and a dungeon as long as it is.
        size=.8*x['luck']*x['bonus']/f;r['middle int, addon']=(r['danger int, addon']+r['rests int, addon'])/2;r['middle int, account']=(size+.2*r['gone int, account']+r['rests int, account'])/2
        if low and rests:r['middle int, replay']=(size+.1*(r['gone int, replay']+r['gone int, replay as high'])+r['rests int, replay'])/2
        r['bars paid, all spells']=a['paid']/line[0][2];r['minutes']=(line[-1][0]-line[0][0])/60;r['times full']=a['full']
        for w in ('start','spirit','pieces','faster'):r['mana from: '+w]=100*a[w]/a['paid']
        for spell,n in a.items():
            if isinstance(spell,int):r['mana from: spell %d'%spell]=100*n/a['paid']
        out.append(r)
    return out
def save(R):
    """What tests/low_healer.py needs of each dungeon: numbers, and who is who by an order of arrival."""
    who={w:i+1 for i,w in enumerate(dict.fromkeys(r['who'] for r in R))};n=lambda v:None if v is None else round(v,3)
    def row(r):
        gone={w:[n(r[k]) for k in ('gone %s, replay'%w,'gone %s, replay as high'%w)+(('gone int, account',) if w=='int' else ())] for w in STATS} if 'gone int, replay' in r else None
        run={w:[n(r.get('rests %s, replay'%w)),n(r['rests %s, account'%w])] for w in STATS}
        return [r['kind'],r['level'],who[r['who']],r['talents'],r['stats'],gone,run,[n(r.get('middle int, replay')),n(r['middle int, account'])]]
    text='{"columns":["class","level","who","talents","stats","gone","run","half"],"rows":[\n'+',\n'.join(json.dumps(row(r),separators=(',',':')) for r in sorted(R,key=lambda r:(KINDS.index(r['kind']),r['level'])))+']}\n'
    low_healer.STORED.write_text(text,encoding='utf-8',newline='')
def tell(a):
    R=rows([a.kind] if a.kind else KINDS)
    if a.save:save(R)
    def middle(l):l=sorted(l);return '%.2f (%.2f to %.2f)'%tuple(l[int(q*len(l))] for q in (.5,.25,.75))
    for name,l in [('all',R)]+[(k,[r for r in R if r['kind']==k]) for k in KINDS]+[('%d to %d'%(b,b+9),[r for r in R if b<=r['level']<b+10]) for b in range(10,60,10)]:
        if not l:continue
        print('\n%s: %d dungeons, %d healers'%(name,len(l),len({r['who'] for r in l})))
        for key in sorted({k for r in l for k in r}-{'kind','level','who','talents','stats'}):
            v=[r[key] for r in l if key in r]
            if len(v)*3>=len(l):print('  %-34s %s'%(key,middle(v)))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what',nargs='?',choices=['read']);ap.add_argument('kind',nargs='?',type=str.upper,choices=KINDS);ap.add_argument('--limit',type=float,default=900);ap.add_argument('--save',action='store_true',help='the four classes, for tests/low_healer.py')
    a=ap.parse_args();(read if a.what else tell)(a)
