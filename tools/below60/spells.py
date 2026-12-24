"""Real fights of a class that casts, beside its engine: what logs.py answers to rules and dps for such a class (docs/AVANT-60.md).

    python tools/below60/logs.py rules MAGE --since 2026-12-05    each spell against its formula, misses, critical strikes, the wand
    python tools/below60/logs.py dps MAGE --since 2026-12-05      alone on one creature: the real DPS beside the beta, then beside the same
                                                                  fight played as he plays it, and what he does with his time
    python tools/below60/logs.py rules DRUID --spells             the Druids who cast, or the Shamans: without it, those who strike count too

His level is not in a log: Class.level finds it, for one player in three has more talents than his own gives.
The numbers of a spell are those of the addon, at the rank that he casts: a gap here is a gap of the addon. What the creature adds or takes away,
Shadow Weaving or a curse, is not in the amount that these rules compare. The log gives the rest, blow by
blow: his spell power, his mana, the buffs that others gave him, how long his casts take."""
import bisect,collections,statistics as st
import caster_ranks,logs,modules
# What a buff of the group adds to the critical strikes of spells: Rallying Cry, Songflower, Slip'kik, Leader of the Pack, Moonkin.
CRIT={'22888':10,'15366':5,'22820':3,'24932':3,'24907':3}
SHOT=5019
# Talents that make a critical strike surer on a frozen target: these characters do not count for the rate of these schools.
FROZEN={'MAGE':('shatter','frost')}
# A buff that turns a share of the Intellect into spell power, for each of its stacks, that the spell power of the log leaves out: the number
# of the Arcane Charge there, and the spell that gives itself one more.
CHARGE={'MAGE':(1337226,.12,4,'arcaneBlast')}
# The talent that makes the shots of a wand stronger, and by how much for each rank.
WAND={k:('wandSpecialization',(0,.13,.25)) for k in ('MAGE','PRIEST')}
# The seconds that a channel lasts, when nothing in a list of casts says it: the next cast cuts it.
CHANNEL={'wrack':6,'mindFlay':3}
# The tree of who casts, in a class where the others strike: it holds the most points.
CASTS={'SHAMAN':0,'DRUID':0}
# Who heals the others has another job, whatever his talents: more than one cast in eight, the wand aside, is one of these and not on himself.
HEALS={'PRIEST':('Renew','Heal','LesserHeal','FlashHeal','GreaterHeal','PrayerOfHealing','PrayerOfMending','PowerWordShield','Penance','HolyNova'),
 'DRUID':('Rejuvenation','Regrowth','HealingTouch','Swiftmend','WildGrowth','Tranquility'),'SHAMAN':('HealingWave','LesserHealingWave','ChainHeal','Riptide')}
# What a demon casts: a tenth of its master's spell power, and all that it does is stronger with this talent, in hundredths for each rank.
DEMON={'WARLOCK':({'firebolt':'Imp','lashOfPain':'Succubus'},'unholyPower',2)}
# The points of a tick that are not the same all along, by its number: Bane of Agony grows by thirds. Then what grows whole: each tick of Mind
# Flay is stronger than the one before.
RAMP={'baneOfAgony':lambda j,count:.5 if j<=count/3 else 1 if j<=2*count/3 else 1.5}
GROWS={'mindFlay':('improvedMindFlay',(0,.18,.35))}
# A tick that other effects of his on the same creature make stronger: the talent, how much for each rank and each of them, which ones.
SIPHON={'wrack':('soulSiphon',.04,('corruption','baneOfAgony','siphonLife'))}
# A spell that another one sends, and the one that is cast. Then the one that jumps to the next creature, weaker: only the first one counts
# here. (Its overload starts from any of them, and does half of what the cast does there: seen on 104 of them.)
SENT={'overload':'lightningBolt'}
JUMPS=('chainLightning',)
LUA=r'''
local M,E,D,C,db=DeltaSimProfiles,DeltaSimEngine,DeltaSimClasses.active.combat,DeltaSimCharacter,DeltaSimCatalog
local spells=DeltaSimCasters.class.spells
real={}
function real.trees() local out={};for j,t in ipairs(DeltaSimData.talentTrees) do local q={};for i,v in ipairs(t.talents) do q[i]=v.key..":"..v.max end;out[j]=table.concat(q," ") end;return table.concat(out,"|") end
function real.sheet(level,code,gear,missing)
 local b={gear={},ench={},suffix={},talents=C.ParseTalentString(code) or {},buffs=M.copy(D.own or {}),consumes={},stones={},poisons={},options={},race="Human",level=level,at=level,warnings={},name="real",loose=true,unlearned={}}
 for slot,id in gear:gmatch("(%d+)=(%d+)") do if db.items[tonumber(id)] then b.gear[tonumber(slot)]=tonumber(id) end end
 for id in missing:gmatch("%d+") do b.unlearned[tonumber(id)]=true end
 return b
end
local function settings(foe,seconds) return {duration=seconds,durationVariation=seconds*.35,rates={},target={level=foe,armor=DeltaSimGrowth.creature(foe),front=true}} end
-- word, school, points, share, what talents multiply, their critical strikes, hit in points, whether it lands whole or not at all, then what
-- it leaves: the points of a tick, its share, the seconds between two, how many, what talents multiply. One line for each spell of the sheet.
function real.numbers(b)
 local p=M.build(b,settings(b.at,20))
 if p.error then return p.error end
 local out={}
 local function talents(row,field,times)
  local n=times and 1 or 0
  for name,effect in pairs(row.talents and row.talents[field] or {}) do local v=D.V(p.talents,name,effect);n=times and n*(1+v/100) or n+v end
  return n
 end
 local rows=D.known(p,spells)
 for word,row in pairs(rows) do
  if row.base and row.coef and row.school then
   local d=row.dot or {tick=0,coef=0,period=0,count=0}
   out[#out+1]=table.concat({word,row.school,row.base+(row.gain or 0),row.coef,talents(row,"direct",true),talents(row,"crit"),talents(row,"hit"),row.binary and 1 or 0,d.tick,d.coef,d.period,d.count,talents(row,row.base==0 and not (row.talents or {}).ticks and "direct" or "ticks",true)},",")
  end
 end
 local best=0
 local power={}
 for _,school in ipairs(D.schools) do best=math.max(best,p.power[school]);power[#power+1]=school..":"..p.power[school] end
 local w=p.bow
 return table.concat(out," "),table.concat(power," "),best,p.spellCrit-p.intellect*p.critPerInt,p.critPerInt,p.baseMana,p.manaMult,p.spellHit,p.pierce,w and (w.min+w.max)/2 or 0,w and w.speed or 0,p.wandHit or 0
end
-- The same character in the fight of the beta, then in his own: as much spell power, mana and haste as the log says, and his habits.
function real.dps(b,a,casts)
 local p=M.build(b,settings(a.foe,a.seconds))
 if p.error then return p.error end
 local best=0
 for _,school in ipairs(D.schools) do best=math.max(best,p.power[school]) end
 p.sp=math.max(0,a.power-best)
 if a.mana then
  local old=p.intellect
  p.intellect=(a.mana/p.manaMult-p.baseMana-20)/15+20;p.mana=a.mana
  p.spellCrit=p.spellCrit+(p.intellect-old)*p.critPerInt-1 -- the sheet is a Human's, who strikes critically once more in a hundred
 end
 p.spellCrit=p.spellCrit+a.crit
 p.castSpeed=a.speed or p.castSpeed
 if a.demon then p.demon=a.demon end
 local beta=E.Run(p,1500,5).dps
 if D.played then D.played(p,casts,a.fights) end
 p.begins=a.begins
 return beta,E.Run(p,1500,5).dps
end'''
def heals(kind,C):
    mine={i for w in HEALS.get(kind,()) for i in caster_ranks.ladder(w)};l=[e for e in C if e['type']=='cast' and e['abilityGameID']!=SHOT]
    return bool(mine) and sum(e['abilityGameID'] in mine and e.get('targetID') not in(None,-1,e['sourceID']) for e in l)>len(l)/8
# How likely it is to have the talent points of so many levels more, none to five: what armor says of 532 players who strike (logs.py), and of the
# demons of 41 Warlocks. Then how likely it is that somebody casts a rank and leaves the next one, that his level has, to the trainer.
AHEAD,LATE=(.62,.02,.02,.02,.02,.30),.15
class Class:
    """The addon of this class, and the names of its spells in a log: a channel strikes with another spell than the one that is cast."""
    def __init__(self,kind):
        try:
            import lupa.luajit21 as J
            modules.LuaRuntime=J.LuaRuntime
        except ImportError:pass
        self.kind,self.vm=kind,modules.load(kind);self.vm.execute('DeltaSimArmory.extend()');self.vm.execute(LUA,name='spells.py');self.real=self.vm.globals().real
        self.trees=[[q.split(':') for q in t.split()] for t in self.real.trees().split('|')]
        self.ranks={w:[q[1] for q in l.values()] for w,l in self.vm.globals().DeltaSimCasterRanks.items() if l[1]}
        self.seconds={q[1]:q[5] for w,l in self.vm.globals().DeltaSimCasterRanks.items() if l[1] for q in l.values() if q[9] and (q[5] or 0)>=1.5 and q[6] and q[6]>8}
        self.casts={i:(w,j) for w,l in self.ranks.items() for j,i in enumerate(l)};self.strikes=dict(self.casts)
        caster_ranks.text(kind)
        for word,_,numbers in caster_ranks.CLASSES[kind][2]:
            if len(self.ranks.get(word,()))==0 or numbers.__code__.co_argcount<2:continue # only a channel strikes with another spell
            for j,i in enumerate(self.ranks[word]):
                q=caster_ranks.spell(i)
                hit=caster_ranks.hurts(q,'A_PERIODIC_TRIGGER_SPELL')['fires'] if numbers is caster_ranks.missiles else caster_ranks.ladder(dict(blizzard='BlizzardTriggered')[word])[j]
                self.strikes[hit]=(word,j)
        self.fired=dict(self.vm.globals().DeltaSimClasses.active.combat.fires or {})
        # Every spell of the class that has ranks, those of no fight included: each says which levels its caster can have.
        self.rungs=[]
        for name in caster_ranks.ladders:
            l=[(i,int(caster_ranks.number('SpellLevel',caster_ranks.data[slice(*caster_ranks.place[i])].split('\n',1)[0]))) for i in caster_ranks.ladder(name) if i in caster_ranks.place]
            if len(l)>1 and all(a[1]<b[1] for a,b in zip(l,l[1:])):self.rungs.append(l)
    def level(self,p):
        """His level. The talents say one that is up to five too high: a talent of the account gives their points sooner. What he wears and the
        ranks that he casts set the least that it can be; a rank that he casts five times and more while the next one is never seen speaks
        against each level that knows the next one."""
        said=p['level'];seen=collections.Counter(e['abilityGameID'] for e in casts(p));need=self.vm.globals().DeltaSimLevels
        least=max([need[g[0]] or 0 for g in p['gear'] if g[0]] or [0]);after=[]
        for l in self.rungs:
            used=[j for j,(i,_) in enumerate(l) if seen[i]]
            if not used:continue
            j=max(used);least=max(least,l[j][1])
            if j+1<len(l) and sum(seen[i] for i,_ in l)>=5 and seen[l[j][0]]>=3:after.append(l[j+1][1])
        worth=lambda k:AHEAD[k]*LATE**sum(n<=said-k for n in after) if said-k>=least else 0
        return said-max(range(6),key=worth) if worth(0) or any(map(worth,range(6))) else said
    def talents(self,p):
        names=logs.NAMES[self.kind];return {names[str(i)]:r for i,r in p['talents'] if str(i) in names}
    def demon(self,p,list_):
        """The demon that is out, by what it casts: one that only strikes counts as a Voidwalker. None without a blow of one."""
        own,_,_=DEMON.get(self.kind,({},'',0));seen=collections.Counter(own.get(self.strikes.get(e['abilityGameID'],(0,))[0],'Voidwalker' if e['abilityGameID']==1 else None) for e in list_ if e['sourceID']!=p['who'])
        for name in list(own.values())+['Voidwalker']:
            if seen[name]>=8:return name
    def sheet(self,p,casts):
        """His sheet, without the ranks that his level has and that he never casts though he casts another one of the same spell."""
        got=self.talents(p);code='-'.join(''.join(str(min(int(m),got.get(k,0))) for k,m in t).rstrip('0') for t in self.trees)
        seen=collections.Counter(self.strikes[e['abilityGameID']] for e in casts if e['abilityGameID'] in self.strikes);missing=[]
        for word,l in self.ranks.items():
            used=[j for (w,j) in seen if w==word]
            if used:missing+=l[max(used)+1:]
        return self.real.sheet(min(59,p['level']),code,','.join('%d=%d'%(i+1,g[0]) for i,g in enumerate(p['gear']) if g[0] and i not in(3,18)),' '.join(map(str,missing)))
def casts(p):return sorted((e for e in logs.events(p['code'],p['fights'],'Casts',p['who']) if e.get('sourceID')==p['who']),key=lambda e:e['timestamp'])
def people(a,K):
    """Who was read already, at his own level: a question about the fights asks the site for nothing (logs.py read does it)."""
    def mine(p):
        got=K.talents(p);points=[sum(got.get(k,0) for k,_ in t) for t in K.trees];return a.kind not in CASTS or points[CASTS[a.kind]]==max(points)
    out=[(n,dict(p,level=K.level(p))) for n,p in enumerate(logs.people(a.kind,a.since)) if n%a.parts==a.part and logs.kept(p) and mine(p)]
    return [(n,p) for n,p in out if p['level']>=10]
def charged(kind,p):
    """How many stacks of that buff he wears at a time."""
    who,_,most,_=CHARGE.get(kind,(0,0,0,''));at,count,n=[],[],0
    for e in sorted((e for e in logs.events(p['code'],p['fights'],'Buffs',p['who']) if e.get('abilityGameID')==who),key=lambda e:e['timestamp']):
        n=dict(applybuff=1,applybuffstack=min(most,e.get('stack',n+1)),removebuff=0,removebuffstack=e.get('stack',n-1)).get(e['type'],n);at.append(e['timestamp']);count.append(n)
    def held(t):
        k=bisect.bisect_right(at,t)-1;return count[k] if k>=0 else 0
    return held
def crits(e):return sum(CRIT.get(b,0) for b in (e.get('buffs') or '').split('.'))

def rules(a):
    K=Class(a.kind);armor={v:i+1 for i,v in enumerate(logs.creatures())}
    by=collections.defaultdict(lambda:collections.defaultdict(list));gaps=collections.defaultdict(lambda:[0,0,0.]);crit=collections.defaultdict(lambda:[0,0,0.]);wand=[];pace=[];shots=[0,0];late=[0,0,0.]
    talent,school=FROZEN.get(a.kind,('',''));gift,gifts=WAND.get(a.kind,('',(0,)));count=0;levels=set()
    for n,p in people(a,K):
        C=casts(p);L=[e for e in C if e['type']=='cast' and e.get('resourceActor')==1 and e.get('classResources')];T=[e['timestamp'] for e in L]
        list_=logs.blows(p);got=K.real.numbers(K.sheet(p,C+[e for e in list_ if e['sourceID']!=p['who']]))
        if len(L)<20 or isinstance(got,str):continue
        count+=1;levels.add(p['level'])
        rows,power,best,crit0,perInt,base,mult,hit,pierce,shot,speed,_=got
        rows={q[0]:[q[1]]+list(map(float,q[2:])) for q in (r.split(',') for r in rows.split())};power={k:float(v) for k,v in (q.split(':') for q in power.split())}
        foe=logs.foes(list_,armor);taken=K.talents(p);put=collections.defaultdict(list)
        for e in C:
            if e['type']=='cast' and e['abilityGameID'] in K.casts:put[K.casts[e['abilityGameID']][0],e.get('targetID'),e.get('targetInstance')].append(e['timestamp'])
        held=charged(a.kind,p);_,part,most,itself=CHARGE.get(a.kind,(0,0,0,''))
        for e in list_:
            i,kind=e['abilityGameID'],e.get('hitType')
            if i==SHOT:
                shots[0]+=1;shots[1]+=kind==0
                if kind==1 and e.get('unmitigatedAmount') and shot:wand.append(e['unmitigatedAmount']/shot/(1+gifts[taken.get(gift,0)]))
            if i not in K.strikes or kind not in(0,1,2):continue
            word,_=K.strikes[i];row=rows.get(K.fired.get(word,word))
            if not row:continue
            of,points,share,times,extra,more,binary,tick,each,period,number,stronger=row
            k=bisect.bisect_right(T,e['timestamp']+30)-1
            if e['sourceID']!=p['who']:
                own,unholy,rank=DEMON.get(a.kind,({},'',0))
                if kind and k>=0 and word in own and e.get('unmitigatedAmount'):by[word][n].append(e['unmitigatedAmount']/((points+share*.1*(L[k].get('spellPower') or 0))*times*(1+rank*taken.get(unholy,0)/100)))
                continue
            if e.get('tick'):
                # It reads the spell power of its own moment. The first one comes a period after the cast.
                if not kind or k<0 or not tick or not e.get('unmitigatedAmount'):continue
                l=put[word,e['targetID'],e.get('targetInstance')];j=bisect.bisect_left(l,e['timestamp'])-1
                since=round((e['timestamp']-l[j])/1000/period) if j>=0 else 0
                if not 1<=since<=number:continue
                talent_,step,beside=SIPHON.get(word,('',0,()))
                there=sum(any(0<e['timestamp']-t<1000*rows[w][9]*rows[w][10]+100 for t in put[w,e['targetID'],e.get('targetInstance')]) for w in beside if w in rows);boost=1+step*taken.get(talent_,0)*there
                if word in GROWS:boost*=(1+GROWS[word][1][taken.get(GROWS[word][0],0)])**(since-1)
                now=L[k]['classResources'][0].get('max') or 0;q=late;q[0]+=1;q[1]+=kind==2;q[2]+=crit0-1+((now/mult-base-20)/15+20)*perInt+extra+crits(e)
                by[word+' tick'][n].append(e['unmitigatedAmount']/((tick*RAMP.get(word,lambda j,count:1)(since,number)+each*((L[k].get('spellPower') or 0)-best+power.get(of,0)))*stronger*boost))
                continue
            if not points:continue # a spell that only leaves something says when it misses, never when it lands
            g=max(-8,min(4,foe[e['targetID']]-p['level'])) if e['targetID'] in foe else None
            if g is not None:q=gaps[g];q[0]+=1;q[1]+=kind==0;q[2]+=max(0,(17 if g>=3 else 4+g)-hit-more-(pierce/6 if binary else 0))
            if not kind or k<0:continue
            now=L[k]['classResources'][0].get('max') or 0
            if now and g is not None and not(taken.get(talent) and of==school):
                q=crit[g];q[0]+=1;q[1]+=kind==2;q[2]+=crit0-1+((now/mult-base-20)/15+20)*perInt+extra+crits(e)
            # The spell power of the cast that sent it, at most six seconds before: that of his best school, less what this one lacks.
            j=next((j for j in range(k,max(-1,k-8),-1) if e['timestamp']-T[j]<=6000 and K.strikes.get(L[j]['abilityGameID'],(0,))[0]==SENT.get(word,word)),None)
            if j is None or not e.get('unmitigatedAmount') or word in JUMPS and (L[j].get('targetID'),L[j].get('targetInstance'))!=(e['targetID'],e.get('targetInstance')):continue
            sp=(L[j].get('spellPower') or 0)+part*min(most,held(T[j]-20)+(word==itself))*((now/mult-base-20)/15+20)
            if word=='arcaneWrath':sp+=.05*now # a share of all his mana
            by[word][n].append(e['unmitigatedAmount']/((points+share*(sp-best+power.get(of,0)))*times))
        line=[e['timestamp'] for e in C if e['abilityGameID']==SHOT and e['type']=='cast']
        near=[(y-x)/1000 for x,y in zip(line,line[1:]) if y-x<4000]
        if speed and len(near)>=8:pace.append(st.median(near)/speed)
    print('%d characters, levels %d to %d\n\nspell             hits  characters  seen/computed, the median of each: middle, half of them'%(count,min(levels),max(levels)))
    for word,d in sorted(by.items(),key=lambda q:-sum(map(len,q[1].values()))):
        m=[st.median(l) for l in d.values() if len(l)>=6]
        if len(m)>=2:
            q=st.quantiles(m,n=4) if len(m)>3 else (min(m),0,max(m));print('%-14s %7d  %10d  %13.3f   %.3f to %.3f'%(word,sum(map(len,d.values())),len(m),st.median(m),q[0],q[2]))
    print('\ncreature   spells   missed  computed      hits  critical  computed')
    for g,(n,m,w) in sorted(gaps.items()):
        c=crit[g]
        if n>=100 and c[0]:print('%+8d %8d  %6.1f %% %6.1f %%  %8d  %6.1f %% %6.1f %%'%(g,n,100*m/n,w/n,c[0],100*c[1]/c[0],c[2]/c[0]))
    if late[0]:print('\nThe ticks: %d, %.1f %% critical, %.1f %% computed'%(late[0],100*late[1]/late[0],late[2]/late[0]))
    if wand:print('\nThe wand: %d shots, %.3f of its damage, %.1f %% missed%s'%(shots[0],st.median(wand),100*shots[1]/shots[0],', a shot every %.2f of its speed'%st.median(pace) if pace else ''))

def alone(list_,pause=5000):
    """Stretches of twelve seconds and more on one creature, without a pause of more than five: a long cast takes three and a half."""
    out,cur=[],[]
    def close():
        if len(cur)>=4 and cur[-1]['timestamp']-cur[0]['timestamp']>=12000:out.append(list(cur))
    for e in list_:
        same=cur and (e['targetID'],e.get('targetInstance'),e['fight'])==(cur[0]['targetID'],cur[0].get('targetInstance'),cur[0]['fight']) and e['timestamp']-cur[-1]['timestamp']<=pause
        if not same:close();cur=[]
        cur.append(e)
    close();return out
def haste(K,C,taken):
    """How much quicker than the row his casts are, when enough of them say it: a buff of the group, a people."""
    begun,seen={},[]
    for e in C:
        i=e['abilityGameID']
        if e['type']=='begincast':begun={i:e['timestamp']}
        elif e['type']=='cast' and i in begun and i in K.seconds:
            word=K.casts[i][0];want=K.seconds[i]-.1*max((taken.get(t,0) for t in K.quicker.get(word,())),default=0);took=(e['timestamp']-begun.pop(i))/1000
            if .7<took/want<1.05:seen.append(want/took)
    return st.median(seen) if len(seen)>=8 else None
def time(K,runs,C,speed):
    """What his time goes to on one creature: casts, the wand, nothing. A twentieth of a second at a time."""
    T=[e['timestamp'] for e in C];out=collections.Counter()
    for r in runs:
        first,last=r[0]['timestamp']/1000,r[-1]['timestamp']/1000;used=[];begun=None;x=bisect.bisect_left(T,first*1000-7000)
        for j,e in enumerate(C[x:bisect.bisect_right(T,last*1000+4000)],x):
            i,t=e['abilityGameID'],e['timestamp']/1000
            if e['type']=='begincast':begun=(t,i)
            elif i==SHOT:used.append((t-1.5,t,'wand'));begun=None
            elif i in K.casts and K.casts[i][0] in CHANNEL:
                cut=C[j+1]['timestamp']/1000 if j+1<len(C) else t+99
                used.append((t,min(t+CHANNEL[K.casts[i][0]],max(t+1.5/speed,cut)),'casts'));begun=None
            elif i in K.casts or i in K.strikes:
                if begun and begun[1]==i:used.append((begun[0],max(t,begun[0]+1.5/speed),'casts'))
                else:used.append((t,t+1.5/speed,'casts') if i in K.casts else (t-.75,t,'casts'))
                begun=None
        n=int((last-first)/.05);line=['nothing']*(n+1)
        for x,y,what in used:
            for k in range(max(0,int((x-first)/.05)),min(n,int((y-first)/.05))):
                if line[k]!='casts':line[k]=what
        for w in line:out[w]+=.05
    return out
def dps(a,each=None):
    """each: what to do with a character, his fight and his casts, in place of the table."""
    K=Class(a.kind);armor={v:i+1 for i,v in enumerate(logs.creatures())}
    K.quicker={w:[t for t in (dict(row.talents.cast.items()) if row.talents and row.talents.cast else {})] for w,row in K.vm.globals().DeltaSimCasters['class'].spells.items()}
    if not each:print('level  foe  seconds   wand  nothing   real   beta  his way   real/beta  real/his way')
    out=[];bare=nurses=0
    for n,p in people(a,K):
        if heals(a.kind,casts(p)):nurses+=1;continue
        both=[e for e in logs.blows(p) if e['abilityGameID'] not in logs.OTHERS];list_=[e for e in both if e['sourceID']==p['who']];runs=alone(list_)
        # What his demon does to that creature meanwhile is his. Nobody beside him: that character is left out, the beta always has a demon.
        theirs=[e for e in both if e['sourceID']!=p['who']];at=[e['timestamp'] for e in theirs];demon=K.demon(p,theirs)
        if a.kind in DEMON and not demon:bare+=1;continue
        total=sum(q[-1]['timestamp']-q[0]['timestamp'] for q in runs)/1000
        if total<45:continue
        total+=sum((q[-1]['timestamp']-q[0]['timestamp'])/(len(q)-1) for q in runs)/1000 # half a pause on each side
        C=casts(p);L=[e for e in C if e['type']=='cast' and e.get('resourceActor')==1 and e.get('classResources')];T=[e['timestamp'] for e in L]
        power,mana,first,used,crit=[],[],[],collections.Counter(),[]
        for r in runs:
            x,y=bisect.bisect_left(T,r[0]['timestamp']-1500),bisect.bisect_right(T,r[-1]['timestamp'])
            for e in L[x:y]:power.append(e.get('spellPower') or 0);mana.append(e['classResources'][0].get('max') or 0);used[e['abilityGameID']]+=1
            if x<y and mana[-1]:first.append(L[x]['classResources'][0]['amount']/max(1,L[x]['classResources'][0].get('max') or 1))
            crit+=[crits(e) for e in r]
        if not power:continue
        near=logs.foes(list_,armor);levels=[near[q[0]['targetID']] for q in runs if q[0]['targetID'] in near];level=min(59,p['level']);speed=haste(K,C,K.talents(p))
        b=dict(demon=demon,seconds=min(60,total/len(runs)),foe=min(63,round(st.mean(levels)) if levels else level),power=st.mean(power),mana=st.median([m for m in mana if m] or [0]) or None,crit=st.mean(crit),speed=speed,begins=min(1,st.mean(first)) if first else None,fights=len(runs))
        if each:each(K,p,K.sheet(p,C+theirs),K.vm.table_from({k:v for k,v in b.items() if v is not None}),K.vm.table_from(dict(used)));continue
        got=K.real.dps(K.sheet(p,C+theirs),K.vm.table_from({k:v for k,v in b.items() if v is not None}),K.vm.table_from(dict(used)))
        if isinstance(got,str):print('%5d  %s'%(p['level'],got));continue
        beside=[e for q in runs for e in theirs[bisect.bisect_left(at,q[0]['timestamp']-1000):bisect.bisect_right(at,q[-1]['timestamp']+1000)] if (e['targetID'],e.get('targetInstance'))==(q[0]['targetID'],q[0].get('targetInstance'))]
        real=sum(e['amount']+e.get('absorbed',0) for q in runs+[beside] for e in q)/total;share=time(K,runs,C,speed or 1);s=sum(share.values())
        out.append((p['level'],real/got[0],real/got[1],share['wand']/s,share['nothing']/s))
        print('%5d %4d %8.0f %5.0f%% %7.0f%% %6.0f %6.0f %8.0f %11.2f %13.2f'%(p['level'],b['foe'],total,100*out[-1][3],100*out[-1][4],real,*got,*out[-1][1:3]))
    def middle(l):
        q=st.quantiles(l,n=4) if len(l)>3 else (min(l),0,max(l));return '%.2f in the middle, half of them between %.2f and %.2f'%(st.median(l),q[0],q[2])
    if nurses:print('%d characters left out: they heal the others'%nurses)
    if bare:print('%d characters left out: nobody fights beside them'%bare)
    if out:print('%d characters. Beside the beta: %s. Beside his own way: %s'%(len(out),middle([q[1] for q in out]),middle([q[2] for q in out])))
    for low in range(10,60,10):
        l=[q for q in out if low<=q[0]<low+10]
        if l:print('levels %d-%d, %2d characters: the wand has %2.0f %% of the time in the middle, %2.0f %% on the average; nothing, %2.0f %%'%(low,low+9,len(l),100*st.median(q[3] for q in l),100*st.mean(q[3] for q in l),100*st.median(q[4] for q in l)))

SHARES=r'''
-- What one point of a school is worth beside one point of every spell, in the fight of the beta then in his own.
function real.shares(b,a,casts)
 local E,D,run,at=DeltaSimEngine,DeltaSimClasses.active.combat,DeltaSimEngine.Run,{}
 E.Run=function(p,n,seed)
  local base=run(p,700,5).dps
  local function more(change) local q=DeltaSimProfiles.copy(p);change(q);return run(q,700,5).dps-base end
  local all,out=more(function(q) q.sp=q.sp+60 end),{}
  for _,s in ipairs(D.schools) do out[#out+1]=s..":"..string.format("%.3f",more(function(q) q[s]=(q[s] or 0)+60;q.power[s]=(q.power[s] or 0)+60 end)/all) end
  at[#at+1]=table.concat(out," ")
  return run(p,1,seed)
 end
 local ok,why=pcall(real.dps,b,a,casts)
 E.Run=run
 return ok and at[2] and at[1].."|"..at[2] or nil
end'''
def schools(a):
    """How much of his spells is Shadow, or Fire: the margin of a piece that gives one school (Beta.lua, changed)."""
    gaps={'alone':[],'mixed':[]};n=[0]
    def one(K,p,sheet,fight,casts):
        if not K.real.shares:K.vm.execute(SHARES)
        got=K.real.shares(sheet,fight,casts)
        if not got:return
        n[0]+=1
        beta,his=({q.split(':')[0]:float(q.split(':')[1]) for q in part.split()} for part in got.split('|'))
        for s in beta:
            if max(beta[s],his[s])>.001 and beta[s]>.03:gaps['alone' if beta[s]>=.97 else 'mixed'].append(his[s]-beta[s])
    dps(a,one)
    print('%s: %d real players'%(a.kind,n[0]))
    for w,l in gaps.items():
        if l:print('  %s: %3d schools, his casts are %.3f away from the beta (root mean square), %.2f at worst'%('who casts one alone  ' if w=='alone' else 'who mixes two schools',len(l),st.mean(x*x for x in l)**.5,max(l,key=abs)))
