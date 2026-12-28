"""Real fights below level 60 beside those of the beta: the public reports of Warcraft Logs (docs/AVANT-60.md).

    python tools/below60/logs.py find 100 --since 2026-12-05     opens so many reports that the sheets of the reference name: who levels there?
    python tools/below60/logs.py find 100 --since 2026-12-05 --zone 90    the same for one dungeon, by its number in the game
    python tools/below60/logs.py read ROGUE                      their blows, their casts and their buffs
    python tools/below60/logs.py rules ROGUE                     armor, misses, dodges, parries, glancing and critical blows, by gap of levels
    python tools/below60/logs.py dps ROGUE                       alone on one creature: the real DPS beside the estimate of the same character
    python tools/below60/logs.py dps SHAMAN.enhancement          the same for one of the two roles of a class that also casts, or DRUID.cat
    python tools/below60/logs.py dps SHAMAN                      the same for those who cast, or DRUID; rules needs --spells to ask about them
    python tools/below60/logs.py dps HUNTER --kept               the same, he and his pet each on stretches of its own; --kept asks for nothing more
    python tools/below60/logs.py schools WARLOCK                 for who casts: how much of his spells is Shadow, or Fire, beside the beta

The key: WCL_ID and WCL_SECRET in the environment, a client of https://www.warcraftlogs.com/api/clients/. It is written nowhere. An hour
gives 1,000 points: a small report costs one of them, ten thousand blows too.
What is read stays in .ref/logs, out of the repository, and each page is asked once. No name is ever asked for.
logs.json says which talent each number is: the rules of the trees (five points a row, what must be full first) and what each player
casts leave one answer for nearly all of them."""
import argparse,base64,bisect,collections,datetime,hashlib,json,os,random,re,statistics as st,sys,time,urllib.error,urllib.request
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
store=root/'.ref/logs'
sys.path[:0]=[str(root/'tools'),str(root/'tests')]
SPEC={'MAGE':1482,'DRUID':1484,'HUNTER':1485,'PALADIN':1486,'PRIEST':1487,'ROGUE':1488,'SHAMAN':1489,'WARLOCK':1490,'WARRIOR':1491}
NAMES=json.loads((here/'logs.json').read_text(encoding='utf8'))
# The role of a class that also casts: the tree where he has most of his points, and the techniques that show it.
STRIKERS={'SHAMAN.ENHANCEMENT':('SHAMAN','enhancement'),'DRUID.CAT':('DRUID','cat')}
CLAWS={1082,3029,5201,9849,9850,5221,6800,8992,9829,9830,1822,1823,1824,9904,1079,9492,9493,9752,9894,9896,1328618,22568,22827,22828,22829}
HIT={0:'miss',1:'hit',2:'crit',4:'block',6:'glance',7:'dodge',8:'parry'}

# ---- the questions
token,spent=None,0
def post(url,body,head):
    for wait in (2,20,60):
        try:return json.load(urllib.request.urlopen(urllib.request.Request(url,body,head),timeout=60))
        except urllib.error.HTTPError as e:
            if e.code not in(429,502,503):raise SystemExit('HTTP %d: %s'%(e.code,url))
            time.sleep(wait)
    raise SystemExit('no answer from '+url)
def ask(query,**variables):
    global token,spent
    if not token:
        key=os.environ.get('WCL_ID','')+':'+os.environ.get('WCL_SECRET','')
        head={'Authorization':'Basic '+base64.b64encode(key.encode()).decode()} if key!=':' else {}
        token=post('https://www.warcraftlogs.com/oauth/token',b'grant_type=client_credentials',head)['access_token']
    r=post('https://forever.warcraftlogs.com/api/v2/client',json.dumps({'query':query,'variables':variables}).encode(),{'Authorization':'Bearer '+token,'Content-Type':'application/json'})
    data=r.get('data') or {}
    spent=(data.get('rateLimitData') or {}).get('pointsSpentThisHour') or spent
    if not data:raise SystemExit(json.dumps(r.get('errors'))[:300])
    return data
def load(name):return json.loads((store/name).read_text()) if (store/name).exists() else {}
def save(name,what):store.mkdir(parents=True,exist_ok=True);(store/name).write_text(json.dumps(what))
def page(code,fights,kind,source):return hashlib.sha1(json.dumps([code,fights,kind,source]).encode()).hexdigest()[:20]+'.json'
def kept(p):
    """Were his blows, his casts and his buffs read already?"""
    return all((store/page(p['code'],p['fights'],what,p['who'])).exists() for what in ('DamageDone','Casts','Buffs'))
def events(code,fights,kind,source):
    name=page(code,fights,kind,source)
    if (store/name).exists():return load(name)
    out,start=[],None
    while True:
        d=ask('query($c:String!,$f:[Int],$s:Float){reportData{report(code:$c){events(fightIDs:$f,startTime:$s,dataType:%s,sourceID:%d,includeResources:true,limit:10000){data nextPageTimestamp}}} rateLimitData{pointsSpentThisHour}}'%(kind,source),c=code,f=fights,s=start)
        e=d['reportData']['report']['events'];out+=e['data'];start=e['nextPageTimestamp']
        if not start:break
    save(name,out);return out

# ---- who levels
def find(a):
    """The reports that the sheets of the reference name, by the first date that the sheet gives."""
    codes={}
    for f in (root/'.ref/forever/docs/evidence').glob('EV-*.md'):
        t=f.read_text(encoding='utf8');days=re.findall(r'20\d\d-\d\d-\d\d',t)
        for c in re.findall(r'\b[A-Za-z0-9]{16}\b',t):
            if re.search(r'\d',c) and re.search('[A-Z]',c) and re.search('[a-z]',c):codes[c]=min(codes.get(c,'9'),min(days or ['9']))
    # Or those of a dungeon where people still level, the last ones first: the site answers few of these questions in an hour.
    if a.zone:
        codes={}
        first=datetime.datetime.fromisoformat((a.since or '2026-11-01')+'T00:00+00:00').timestamp()*1000
        for x in ask('query($s:Float){reportData{reports(gameZoneID:%d,startTime:$s,limit:100){data{code startTime}}} rateLimitData{pointsSpentThisHour}}'%a.zone,s=first)['reportData']['reports']['data']:codes[x['code']]=(a.since or '')
    seen=load('reports.json');pool=sorted(c for c,d in codes.items() if c not in seen and d>=(a.since or ''))
    random.Random(a.seed).shuffle(pool)
    for k in range(0,min(a.n,len(pool)),20):
        part=pool[k:k+20]
        d=ask('{'+''.join('r%d:reportData{report(code:"%s"){startTime fights(translate:false){id averageItemLevel gameZone{id}}}}'%(j,c) for j,c in enumerate(part))+' rateLimitData{pointsSpentThisHour}}')
        for j,c in enumerate(part):
            x=(d.get('r%d'%j) or {}).get('report');low=[]
            if x:
                zones={f['id']:(f['gameZone'] or {}).get('id') for f in x['fights']}
                some=[f['id'] for f in x['fights'] if f['averageItemLevel'] and f['averageItemLevel']<48][:60]
                if some:
                    for e in ask('query($f:[Int]){reportData{report(code:"%s"){events(fightIDs:$f,dataType:CombatantInfo,limit:2000){data}}} rateLimitData{pointsSpentThisHour}}'%c,f=some)['reportData']['report']['events']['data']:
                        n=9+sum(t['rank'] for t in e.get('talentTree') or [])
                        if n<60:low.append({'fight':e['fight'],'who':e['sourceID'],'spec':e['specID'],'level':n,'talents':[[t['id'],t['rank']] for t in e['talentTree']],'gear':[[g['id'],g.get('permanentEnchant')] for g in e['gear']],'agility':e['agility'],'zone':zones.get(e['fight'])})
                seen[c]={'at':x['startTime'],'zones':zones,'low':low}
            else:seen[c]=None
        save('reports.json',seen)
        if spent>a.limit:break
    count=collections.Counter()
    for x in seen.values():
        for q in {(e['who'],e['spec'],e['level']//10*10) for e in (x or {}).get('low',[])}:count[q[1:]]+=1
    for kind,spec in SPEC.items():print(kind,'  '.join('%d-%d: %d'%(l,l+9,count[spec,l]) for l in range(10,60,10)))
    print(len(seen),'reports opened,',round(spent),'points spent this hour')
def people(kind,since=None):
    """One character, one outfit, and the fights of the same place until he changes it."""
    out=[];first=datetime.datetime.fromisoformat(since+'T00:00+00:00').timestamp()*1000 if since else 0
    for code,x in load('reports.json').items():
        if not x or x['at']<first:continue
        zones={int(k):v for k,v in x['zones'].items()}
        for who in sorted({e['who'] for e in x['low'] if e['spec']==SPEC[kind]}):
            mine=sorted((e for e in x['low'] if e['who']==who),key=lambda e:e['fight'])
            for k,e in enumerate(mine):
                # A Paladin who strikes has Seal of Command, or no level for it yet.
                if kind=='PALADIN' and e['level']>21 and not any(i==130425 for i,_ in e['talents']):continue
                after=mine[k+1]['fight'] if k+1<len(mine) else 10**9
                out.append(dict(e,code=code,fights=[f for f in sorted(zones) if e['fight']<=f<after and zones[f]==e['zone']][:40]))
    return sorted(out,key=lambda e:e['level'])
def read(a):
    n=0
    for p in people(a.kind,a.since):
        # The blows that a Warrior receives give him rage.
        for what in ('DamageDone','Casts','Buffs')+(('DamageTaken',) if a.kind=='WARRIOR' else ()):n+=len(events(p['code'],p['fights'],what,p['who']))
        if spent>a.limit:break
    print(n,'events kept,',round(spent),'points spent this hour')

# ---- the rules
def creatures():
    """The armor of a creature gives its level: the table of the game that Growth.lua holds."""
    rows=re.search(r'local creatures=\{(.*?)\}',(root/'DeltaSim/Growth.lua').read_text(encoding='utf8'),re.S).group(1)
    return [int(n) for n in rows.replace('\r','').replace('\n','').split(',')]
def blows(p):return sorted((e for e in events(p['code'],p['fights'],'DamageDone',p['who']) if e['type']=='damage'),key=lambda e:e['timestamp'])
def foes(list_,armor):
    seen=collections.defaultdict(set)
    for e in list_:
        if e.get('resourceActor')==2 and e.get('armor') in armor:seen[e['targetID']].add(armor[e['armor']])
    return {k:max(v) for k,v in seen.items()}
def held(e):
    """What armor/(armor+k) needs for k to take away what this white blow or this Auto Shot lost, in levels: 400+85*level."""
    if e['abilityGameID'] not in(1,75) or e.get('hitType')!=1 or not e.get('armor') or not e.get('mitigated') or e.get('unmitigatedAmount',0)<60 or e.get('overkill') or e.get('absorbed') or e.get('blocked'):return
    m=1-e['amount']/e['unmitigatedAmount'];return (e['armor']*(1/m-1)-400)/85 if .02<m<.9 else None
# An account can hold a talent of Legacy, Talented: each of its five ranks gives the first talent point a level sooner, and one player in three
# has them all. Nine levels and his points then say up to five levels too many.
TALENTED=5
def level(p):
    """The same character at his true level: what armor takes away from his white blows or from his Auto Shots tells it. sure: whether they do.
    Without enough of them, or when the gap has another size (something of his goes through armor), the level stays that of his talents.
    A pet has a level of its own: five in a hundred and sixty are three to six under their master's."""
    marks=[v for v in (held(e) for e in blows(p) if e['sourceID']==p['who']) if v is not None]
    gap=p['level']-int(st.median(marks)+.2) if len(marks)>=25 else None
    sure=gap is not None and -2<gap<=TALENTED # a level that he wins on the way counts below nothing
    return dict(p,sure=sure,level=p['level']-max(0,gap) if sure else p['level'])
def rules(a):
    armor={v:i+1 for i,v in enumerate(creatures())};table=collections.defaultdict(collections.Counter)
    print('level     blows   armor says')
    for p in people(a.kind,a.since):
        if a.kept and not kept(p):continue
        list_=blows(p);marks=[(n,held(e)) for n,e in enumerate(list_)];marks=[m for m in marks if m[1] is not None]
        if len(marks)<40:continue
        p=level(p);own=st.median(v for _,v in marks);print('%5d %9d %9.1f%s'%(p['level'],len(marks),own,'' if abs(own-p['level'])<2.5 else '   (a talent or a debuff goes through it)'))
        if not -.7<own-p['level']<2.6:continue
        foe=foes(list_,armor);at=[n for n,_ in marks]
        for n,e in enumerate(list_):
            if e['abilityGameID']!=1 or e.get('tick') or e['targetID'] not in foe:continue
            # A level won on the way shows in what armor takes away.
            k=bisect.bisect_right(at,n);now=max(p['level'],round(st.median(v for _,v in marks[max(0,k-20):k+21])))
            table[max(-6,min(4,foe[e['targetID']]-now))][HIT.get(e['hitType'],'other')]+=1
    print('\ncreature   blows  '+'  '.join('%6s'%w for w in HIT.values()))
    for gap in sorted(table):
        n=sum(table[gap].values())
        if n>=100:print('%+8d %7d  '%(gap,n)+'  '.join('%6.1f'%(100*table[gap][w]/n) for w in HIT.values()))

# ---- the bonuses that he got in the world
# The attack power of a log counts Rallying Cry already; its critical strikes and the haste of the other two stand nowhere. A blow says what lies
# on who strikes, but for Might of Stormwind: the site never writes its number there. The pace of his white blows tells it: two of one hand fall
# as far apart as his weapon is slow, or 1.15 times closer, and nearly nothing between the two.
RALLY,WARCHIEF,STORMWIND='22888','16609',460939
QUICK={'5171','6774','13877','20554','6150','3045','2825','7396','13494','12966','12967','12968','12969','12970','16257','16277','16278','16279','16280'} # what quickens for a while
def carries(e,id):return id in (e.get('buffs') or '').split('.')
def paced(times,speeds,by):
    """How many pairs of white blows stand as far apart as one of these weapons says, quickened so much."""
    n=0
    for l in times:
        for i,t in enumerate(l):
            for u in l[i+1:i+6]:n+=any(abs(u-t-s/by)<.04 for s in speeds)
    return n
def world(p,runs,speeds,white=1):
    """What he carried in these stretches: [the spells of the sheet, the share of his blows], and whether his pace said it."""
    own=[e for q in runs for e in q if e['sourceID']==p['who']]
    turns=sorted((e['timestamp'],e['type']) for e in events(p['code'],p['fights'],'Buffs',p['who']) if e.get('abilityGameID')==STORMWIND and e.get('targetID')==p['who'] and e['type'] in('applybuff','removebuff'))
    calm=[e for e in own if e['abilityGameID']==white and not any(carries(e,i) for i in QUICK)]
    def rate(part):
        times=[[e['timestamp']/1000 for e in part if q[0]['timestamp']<=e['timestamp']<=q[-1]['timestamp']] for q in runs]
        plain,fast=(max(paced(times,speeds,k+d) for d in (-.01,0,.01)) for k in (1,1.15))
        return None if plain+fast<4 or max(plain,fast)<1.5*min(plain,fast) else fast>plain
    said=rate([e for e in calm if not carries(e,WARCHIEF)]) if not turns and speeds else None
    def quick(e):
        if carries(e,WARCHIEF):return True
        if turns:
            before=[w for t,w in turns if t<=e['timestamp']]
            return before[-1]=='applybuff' if before else turns[0][1]=='removebuff'
        # Without a pace, as most do: who has one of them has the other.
        return said if said is not None else carries(e,RALLY)
    by=collections.Counter((carries(e,RALLY),quick(e)) for e in own)
    return [([int(RALLY)]*a+[STORMWIND]*b,n/len(own)) for (a,b),n in sorted(by.items())],said is not None or bool(turns) or all(carries(e,WARCHIEF) for e in own)
# ---- the DPS
FIGHT='''
-- The skills that the pet of a Hunter used, at the rank where they were seen; no pet at all when none struck.
if taught then
 Enum.SpellBookSpellBank={Player=0,Pet=1}
 C_SpellBook=C_SpellBook or {};C_SpellBook.IsSpellKnown=function(id,bank) return not bank or taught[id]==true end
 if not next(taught) then S.sheet.options.pet="PetNone" end
end
S.beta.set(true)
if imbue then S.sheet.options=S.sheet.options or {};S.sheet.options.imbue=imbue end
-- Those who level keep to Claw, from behind as well.
if clawed and behind then S.sheet.options=S.sheet.options or {};S.sheet.options.place="side" end
for hand,rank in pairs(poisoned) do S.sheet.poisons=S.sheet.poisons or {};S.sheet.poisons[hand]={kind="IP",rank=rank} end
S.sheet.buffs=S.sheet.buffs or {};S.sheet.lived=true
for id,k in pairs(DeltaSimAuras.world) do S.sheet.buffs[k]=nil end
for _,id in pairs(far) do S.sheet.buffs[DeltaSimAuras.world[id]]=id end
local p=M.build(S.sheet,{duration=seconds,durationVariation=seconds*.35,target={level=foe,armor=DeltaSimGrowth.creature(foe),front=not behind,block=1}})
if p.error then return p.error end
-- The attack power that a Hunter's log gives is the one of his bow, his aspect counted.
if DeltaSimClasses.active.key=="HUNTER" then
 local aspect=S.class.combat.known(p).aspect
 local more=power and power-(aspect and aspect.points or 0)-p.rap or 0
 p.rap,p.ap=p.rap+more,p.ap+more
 -- In a group nobody asks his pet to hold the creature.
 if behind then p.options.growl=false end
elseif power then p.ap=power-(clawed and 7*(p.mh.min+p.mh.max) or 0) end
-- Whoever does not face the creature is in a group. What comes back in minutes is not played for each creature.
if behind then p.options.cooldowns,p.options.useVanishGarrote=false,false end
-- The attack power of a log already holds the Warrior's shout.
if DeltaSimClasses.active.key=="WARRIOR" then p.buffs=p.buffs or {};p.buffs.battleShout=true end
-- What a talent makes of his Intellect is not in the spell power of a log.
if spells and p.sp then p.sp=spells+(.12*(p.talents.championOfTheLight or 0)+(p.mind or 0))*(p.intellect or 0) end
local r,pet=DeltaSimEngine.Run(p,1500,5),0
if taught then
 for name,a in pairs(r.abilities) do
  local hers=name=="Pet Attack"
  for _,skill in pairs(DeltaSimClasses.active.petSkills) do hers=hers or name==skill.name end
  if hers then pet=pet+a.dps end
 end
end
return r.dps,pet'''
# What others give, or a people: the estimate leaves it out.
OTHERS={8516,10608,10610,16368,1260198,7294,10298,10299,10300,1075,8914,9756}
# The strikes of Windfury Totem are his own when a Shaman strikes. What sits on his weapon, by its hits.
GUSTS={8516,10608,10610}
IMBUES={'flametongue':(10444,29469,29470),'frostbrand':(8034,8037,10458,16352,16353)}
PET=5 # a pet: by its skills, two or three seconds apart
def pause(swing,least=2):
    """The longest pause between two gestures of who still fights, as the addon counts it (Beta.lua, B.pause): what his slowest weapon takes from one blow
    to the next, his haste counted, then a second and a half for a step or a spell. least: 3.5 for a long cast, and for a tank who turns around."""
    return max(least,swing or 0)+1.5
def swings(kind,role=None):
    """A question about his pieces, by their numbers: what each weapon that he strikes with takes, the paw of a cat or of a bear in their place, a bow
    with the quiver of its Hunter."""
    import advice
    ask=advice.session(kind,role,40,'Alliance','').eval('function(id) local i=DeltaSimCatalog.items[id];return i and i.low and i.speed or 0 end')
    def weapons(p):
        if role in('cat','bear'):return (1.0 if role=='cat' else 2.5,)
        gear=[g[0] or 0 for g in p['gear']]+[0]*19
        return (ask(gear[17])/1.1,) if kind=='HUNTER' else tuple(s for s in (ask(gear[15]),ask(gear[16])) if s)
    return weapons
def alone(list_,longest=3.5):
    """Stretches of twelve seconds and more on one creature, without a pause longer than that."""
    out,cur=[],[]
    def close():
        if len(cur)>=8 and cur[-1]['timestamp']-cur[0]['timestamp']>=12000:out.append(list(cur))
    for e in list_:
        same=cur and (e['targetID'],e.get('targetInstance'),e['fight'])==(cur[0]['targetID'],cur[0].get('targetInstance'),cur[0]['fight']) and e['timestamp']-cur[-1]['timestamp']<=1000*longest
        if not same:close();cur=[]
        cur.append(e)
    close();return out
def span(runs):
    """The seconds of these stretches. The first blow opens one: half a pause between two blows stands on each side."""
    return sum((q[-1]['timestamp']-q[0]['timestamp'])*(1+1/(len(q)-1)) for q in runs)/1000
def lasting(kind,role=None):
    """What goes on by itself once it is cast, in seconds, by the number of the spell: the addon holds it (Beta.lua, B.lasting)."""
    import advice
    role=role or dict(DRUID='balance',SHAMAN='elemental').get(kind)
    return dict(advice.session(kind,role,40,'Alliance','').eval('S.beta.lasting()').items())
def acting(p,runs,pause,pet=(),goes={}):
    """The seconds of these stretches as the game can time them (Review.lua): it tells when he casts and when his weapons strike, never when a poison
    ticks. From his first gesture to his last one, without the pauses that are longer than this; half a pause between two of them on each side. goes:
    the spells that go on by themselves count as long as they do. The
    skills of a pet are its gestures, when it has one in eight seconds; without them its blows time it."""
    if pet:made=[e['timestamp']/1000 for e in pet if e['abilityGameID']!=1 and not e.get('tick')]
    else:
        cast=[e for e in events(p['code'],p['fights'],'Casts',p['who']) if e['type']=='cast' and e.get('sourceID')==p['who'] and e['abilityGameID'] not in(1,75)]
        made=[e['timestamp']/1000+k for e in cast for k in range(0,int(goes.get(e['abilityGameID'],0))+1,3)]
        made+=[e['timestamp']/1000 for q in runs for e in q if e['abilityGameID'] in(1,75) and e['sourceID']==p['who'] and not e.get('tick')]
    made.sort();long=span(runs);out=n=0
    for q in runs:
        near=made[bisect.bisect_left(made,q[0]['timestamp']/1000-.3):bisect.bisect_right(made,q[-1]['timestamp']/1000+.3)];n+=len(near)
        for own in split(near,pause):out+=(own[-1]-own[0])*(1+1/(len(own)-1)) if len(own)>1 else 1.5
    return long if not out or pet and n<long/8 else out
def split(times,pause):
    out=[]
    for t in times:
        if not out or t-out[-1][-1]>pause:out.append([])
        out[-1].append(t)
    return out
def apart(p,list_):
    """The blows of a Hunter, his hawks' among them, and those of his pet: of all that strikes white blows for him, the one that has a skill
    too, or strikes most. A trap has a number of its own as well. He seldom starts and stops with his pet: each is measured on its own
    stretches."""
    does=collections.defaultdict(collections.Counter)
    for e in list_:
        if e['sourceID']!=p['who']:does[e['sourceID']][e['abilityGameID']]+=1
    beasts={k:v for k,v in does.items() if v[1]}
    pet={k for k,v in beasts.items() if len(v)>1} or set(sorted(beasts,key=lambda k:-beasts[k][1])[:1])
    return [e for e in list_ if e['sourceID'] not in pet],[e for e in list_ if e['sourceID'] in pet]
def faces(runs):
    """How much of the time the creature looks at him, as his own blows tell it: in front it parries and blocks one in ten, from behind none."""
    kinds=collections.Counter(e.get('hitType') for q in runs for e in q if not e.get('tick'))
    return min(1,10*(kinds[4]+kinds[8])/max(1,sum(kinds[k] for k in (1,2,4,6,7,8))))
SUNDER={7386,7405,8380,11596,11597}
def struck(p,runs):
    """Whether the creature looks at him: a blow in five seconds at least, when it strikes every two."""
    taken=[e for e in events(p['code'],p['fights'],'DamageTaken',p['who']) if e['type']=='damage' and e['abilityGameID']==1 and e.get('targetID')==p['who']]
    return sum(q[0]['timestamp']<=e['timestamp']<=q[-1]['timestamp'] and e.get('sourceID')==q[0]['targetID'] for q in runs for e in taken)>=sum(q[-1]['timestamp']-q[0]['timestamp'] for q in runs)/5000
def dps(a):
    import advice
    names,armor,trees=NAMES[a.kind],{v:i+1 for i,v in enumerate(creatures())},None
    goes=lasting(a.kind) if a.kind=='HUNTER' else {};weapons=swings(a.kind,a.role)
    shares=[];told,carried_,beside=collections.Counter(),collections.Counter(),collections.defaultdict(list)
    print('level  foe  seconds  real  estimate  real/estimate')
    for n,p in enumerate(people(a.kind,a.since)):
        if n%a.parts!=a.part or p['level']<10 or a.kept and not kept(p):continue
        p=level(p);list_=[e for e in blows(p) if e['abilityGameID'] not in OTHERS or a.role=='enhancement' and e['abilityGameID'] in GUSTS];pets=[]
        his=list_
        if a.kind=='HUNTER':his,hers=apart(p,list_);hers_=hers;pets=alone(hers,PET)
        # The pace of his weapon says how long a pause is, and his haste the pace: read once at the pace of the weapon alone, then at his.
        mine=weapons(p);ranged=a.kind=='HUNTER';slowest=max(mine,default=0)
        def carried(runs):return world(p,runs,() if ranged else mine)
        runs=alone(his,pause(slowest))
        if runs:slowest/=1.15 if sum(n for ids,n in carried(runs)[0] if STORMWIND in ids)>.5 else 1
        runs=alone(his,pause(slowest))
        if span(runs)<60:continue
        total=acting(p,runs,pause(slowest),goes=goes)
        worn=','.join('%d=%d'%(i+1,g[0]) for i,g in enumerate(p['gear']) if g[0] and i not in(3,18))
        role=a.role or {'PALADIN':'retribution','WARRIOR':'fury'}.get(a.kind)
        if not trees:
            vm=advice.session(a.kind,role,p['level'],'Alliance',worn)
            trees=[[q.split(':') for q in t.split()] for t in vm.execute('local out={};for j,t in ipairs(DeltaSimData.talentTrees) do local q={};for i,v in ipairs(t.talents) do q[i]=v.key..":"..v.max end;out[j]=table.concat(q," ") end;return table.concat(out,"|")').split('|')]
        got={names[str(i)]:r for i,r in p['talents'] if str(i) in names}
        code='-'.join(''.join(str(min(int(m),got.get(k,0))) for k,m in t).rstrip('0') for t in trees)
        if a.role:
            points=[sum(map(int,t)) for t in code.split('-')];clawed=sum(e['abilityGameID'] in CLAWS for q in runs for e in q)
            # A bear is another role, and so is who heals or casts.
            if points[1]!=max(points) or a.role=='cat' and clawed<total/6:continue
        if a.kind=='WARRIOR':
            points=[sum(map(int,t)) for t in code.split('-')]
            # Who protects the others has another job: his talents say it, or Sunder Armor on every occasion.
            if points[2]==max(points) or sum(e['type']=='cast' and e['abilityGameID'] in SUNDER and any(q[0]['timestamp']<=e['timestamp']<=q[-1]['timestamp'] for q in runs) for e in events(p['code'],p['fights'],'Casts',p['who']))>total/8:continue
            role='arms' if points[0]>=points[1] else 'fury'
        vm=advice.session(a.kind,role,p['level'],'Alliance',worn,talents=code)
        low,high,speed,two,kind=vm.eval('(function() local i=DeltaSimCatalog.items[S.live.gear[16]] or {};return i.low or 1,i.high or 2,i.speed or 2,i.hand==4,i.wt or "" end)()')
        casts=[e for e in events(p['code'],p['fights'],'Casts',p['who']) if e['type']=='cast' and e.get('resourceActor')==1 and (a.role!='cat' or e['abilityGameID'] in CLAWS)]
        # The attack power of a log is that of the sheet, and what the weapon in his right hand is worth: the paw of a cat.
        more=0 if a.role=='cat' else int(14*(low+high)/2/(3.3 if two else 1.7 if kind=='Dagger' else 2.4))
        g=vm.globals();g.clawed=a.role=='cat';hits_=collections.Counter(e['abilityGameID'] for q in runs for e in q)
        g.imbue=next((w for w,ids in IMBUES.items() if a.role=='enhancement' and sum(hits_[i] for i in ids)>5),None)
        landed=sum(e['hitType'] in(1,2,4,6) and not e.get('tick') for e in list_)
        venom=[e['abilityGameID'] for e in list_ if e['abilityGameID'] in(8680,8685,8689,11335,11336,11337)]
        rank=[8680,8685,8689,11335,11336,11337].index(max(venom))+1 if venom else 0;share=len(venom)/max(1,landed)
        g.poisoned=vm.table_from({h:rank for h in (('mh','oh') if share>.13 else ('oh',) if share>.04 else ())})
        near=foes(list_,armor);levels=[near[q[0]['targetID']] for q in runs if q[0]['targetID'] in near]
        g.seconds,g.foe=min(120,total/len(runs)),min(63,round(st.mean(levels)) if levels else p['level'])
        # Nobody parries a shot: the blows of his pet say whether the creature looks at it.
        front=float(struck(p,runs)) if a.kind=='WARRIOR' else faces(pets if a.kind=='HUNTER' else runs)
        g.taught=vm.table_from({e['abilityGameID']:True for e in hers}) if a.kind=='HUNTER' else None
        g.power=st.mean(e['attackPower'] for e in casts)-more if casts else None;g.spells=st.mean(e['spellPower'] for e in casts) if casts else None
        both=[]
        # A Hunter's quiver quickens his shots as much as the bonus does: his own blows are too few to say it, he has it when he has the other one.
        had,sure=carried(runs);told[sure]+=1
        if a.without:had=[([],1)]
        for ids,part in had:carried_[tuple(ids)]+=part
        for behind,share_ in ((True,1-front),(False,front)):
            for ids,part in had:
                if share_*part>0:g.behind=behind;g.far=vm.table_from(ids);both.append((vm.execute(FIGHT),share_*part))
        both=[(x if isinstance(x,str) else (x if isinstance(x,tuple) else (x,0)),y) for x,y in both]
        wrong=[x for x,_ in both if isinstance(x,str)]
        if wrong:print('%5d  %s'%(p['level'],wrong[0]));continue
        mine,hers=(sum(x[k]*y for x,y in both) for k in (0,1))
        def rate(runs,seconds):return sum(e['amount']+e.get('absorbed',0) for q in runs for e in q)/seconds
        real=rate(runs,total);more=''
        if hers:
            if span(pets)<45:continue
            seconds=acting(p,pets,PET,hers_)
            pet=rate(pets,seconds);more='   he %.2f, his pet %.2f'%(real/(mine-hers),pet/hers);real+=pet
        shares.append(real/mine);beside[sum(n for ids,n in had if ids)>.5].append(real/mine)
        print('%5d %4d %8.0f %5.0f %9.0f %11.2f%s%s'%(p['level'],g.foe,total,real,mine,real/mine,more,'' if p['sure'] else '   (the level of his talents)'))
    n=sum(carried_.values())
    if n:print('From the world: '+', '.join('%s %.0f%%'%({():'nothing',(22888,):'Rallying Cry',(460939,):'the haste'}.get(k,'both'),100*v/n) for k,v in sorted(carried_.items()))+'; his pace or a pose says it for %d in %d'%(told[True],sum(told.values()))+''.join('; %d who carry %s most of the time: %.2f in the middle'%(len(beside[k]),w,st.median(beside[k])) for k,w in ((False,'nothing'),(True,'one of them')) if len(beside[k])>3))
    if len(shares)>3:q=st.quantiles(shares,n=4);print('%d characters, %.2f in the middle, half of them between %.2f and %.2f'%(len(shares),st.median(shares),q[0],q[2]))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);sub=ap.add_subparsers(dest='what',required=True)
    f=sub.add_parser('find');f.add_argument('n',type=int);f.add_argument('--seed',type=int,default=1);f.add_argument('--zone',type=int)
    for w in ('read','rules','dps','schools'):sub.add_parser(w).add_argument('kind',type=str.upper,choices=['DRUID','MAGE','PRIEST','SHAMAN','WARLOCK'] if w=='schools' else sorted([*(NAMES if w=='dps' else SPEC),*(STRIKERS if w=='dps' else ())]))
    for q in sub.choices.values():q.add_argument('--since');q.add_argument('--limit',type=float,default=900);q.add_argument('--part',type=int,default=0);q.add_argument('--parts',type=int,default=1);q.add_argument('--without',action='store_true',help='leaves the bonuses of the world out of the estimate, as before 0.44.1');q.add_argument('--kept',action='store_true',help='only what was read already: asks for nothing');q.add_argument('--spells',action='store_true',help='the Shamans and the Druids who cast, instead of those who strike')
    a=ap.parse_args();do={'find':find,'read':read,'rules':rules,'dps':dps};a.role=None
    if a.what=='dps' and a.kind in STRIKERS:a.kind,a.role=STRIKERS[a.kind]
    # A class that casts has its own questions: no armor, no white blow, a wand.
    # Among the Shamans and the Druids, dps names those who strike: the others cast.
    if a.what=='schools' or a.what in('rules','dps') and (a.kind in('MAGE','WARLOCK','PRIEST') or a.spells or a.what=='dps' and a.kind in('SHAMAN','DRUID')) and not a.role:
        sys.modules['logs']=sys.modules['__main__'];import spells;do=vars(spells)
    do[a.what](a)
