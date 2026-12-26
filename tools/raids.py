"""Real raiders of level 60 on a boss who stands alone, played again by DeltaSim: the band of docs/MOTEUR.md, B.raid in Beta.lua.

    python tools/raids.py find 8           opens so many pages of public reports of raids, and keeps who fought there with what
    python tools/raids.py read 60          the blows and the casts of so many players of each role
    python tools/raids.py play ROGUE 1     the same fights by DeltaSim: his outfit, talents, buffs and time, then a whole raid's preparation
    python tools/raids.py table            the table of Beta.lua, from what play found

The key and the limits are those of tools/below60/logs.py: 1,000 points an hour, a third of one for a player. What is read stays in
.ref/logs, out of the repository. No name is ever asked for. A role is a tree, from 1 to 3: the one that holds most of the points."""
import argparse,collections,datetime,json,random,re,statistics as st,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'tools'),str(root/'tests'),str(root/'tools/below60')]
import advice,logs
# Ancient of Decay and Chillhowl: one target, nobody hurried. The Well of Sorrow stands alone too, but gives twice the strikes.
LONE=(53344,53491)
SINCE=datetime.datetime(2026,12,8,tzinfo=datetime.timezone.utc).timestamp()*1000
ROLES={'ROGUE':{1:None,2:None,3:None},'HUNTER':{1:None,2:None,3:None},'PALADIN':{3:'retribution'},'WARRIOR':{1:'arms',2:'fury'},
    'MAGE':{1:'arcane',2:'fire',3:'frost'},'WARLOCK':{1:'affliction'},'PRIEST':{3:'shadow'},'SHAMAN':{1:'elemental',2:'enhancement'},'DRUID':{1:'balance',2:'cat'}}
RACES='Human Dwarf NightElf Gnome Orc Undead Tauren Troll HighOrderSkyborne WindshaperSkyborne'.split()
DEADLY={2818:1,2819:2,11353:3,11354:4,25349:5}
INSTANT,WINDFURY,DISH={8680,8685,8689,11335,11336,11337},{8516,10608,10610},1249520
LEAST=20

def trees(vm):
    lists=vm.execute('local o={};for j,t in ipairs(DeltaSimData.talentTrees) do local q={};for i,v in ipairs(t.talents) do q[i]=v.key..":"..v.max end;o[j]=table.concat(q," ") end;return table.concat(o,"|")')
    return [[(k,int(m)) for k,m in (q.split(':') for q in t.split())] for t in lists.split('|')]
def code(kind,q,trees):
    """His talents as the game writes them, or None when one of them has no name yet."""
    got={logs.NAMES[kind].get(str(i)):n for i,n in q['talents']}
    c=[''.join(str(min(m,got.get(k,0))) for k,m in t) for t in trees]
    points=[sum(map(int,t)) for t in c]
    return ('-'.join(t.rstrip('0') for t in c),points.index(max(points))+1) if sum(points)==51 else (None,None)

def find(pages):
    kept,found=logs.load('raids60.json'),{}
    for zone in (3005,3006):
        for page in range(1,pages+1):
            d=logs.ask('query($s:Float){reportData{reports(zoneID:%d,startTime:$s,limit:50,page:%d){data{code startTime}}} rateLimitData{pointsSpentThisHour}}'%(zone,page),s=SINCE)
            for x in d['reportData']['reports']['data']:found[x['code']]=x['startTime']
    todo=[c for c in found if c not in kept]
    def many(parts):return logs.ask('{'+''.join('r%d:reportData{report(code:"%s"){%s}}'%(j,c,what) for j,(c,what) in enumerate(parts))+' rateLimitData{pointsSpentThisHour}}')
    for k in range(0,len(todo),12):
        part=todo[k:k+12];d=many([(c,'fights(killType:Kills){id encounterID startTime endTime size}') for c in part]);kills={}
        for j,c in enumerate(part):kills[c]=[f for f in ((d.get('r%d'%j) or {}).get('report') or {'fights':[]})['fights'] if (f.get('size') or 0)>=10 and f['encounterID']>3000]
        lone=[(c,f['id']) for c in part for f in kills[c] if f['encounterID'] in LONE][:40];who=collections.defaultdict(list)
        d=many([(c,'events(fightIDs:[%d],dataType:CombatantInfo,limit:100){data}'%f) for c,f in lone]) if lone else {}
        for j,(c,f) in enumerate(lone):
            for e in (((d.get('r%d'%j) or {}).get('report') or {}).get('events') or {}).get('data') or []:
                who[c].append({'fight':f,'who':e['sourceID'],'spec':e['specID'],'stats':[e.get(w) for w in ('strength','agility','stamina','intellect','spirit')],
                    'talents':[[t['id'],t['rank']] for t in e.get('talentTree') or []],'gear':[[g['id'],g.get('permanentEnchant'),g.get('temporaryEnchant')] for g in e['gear']],'auras':[[a['ability'],a.get('stacks')] for a in e.get('auras') or []]})
        for c in part:kept[c]={'at':found[c],'kills':kills[c],'who':who[c]}
        logs.save('raids60.json',kept)
        if logs.spent>640:break
    print(len(kept),'reports,',sum(len(r['who']) for r in kept.values()),'players;',round(logs.spent),'points spent')

def read(most):
    kept,have=logs.load('raids60.json'),logs.load('alone60.json')
    for kind,roles in ROLES.items():
        shape=trees(advice.session(kind,next(iter(roles.values())),60))
        for tree in roles:
            pool=[]
            for c,r in kept.items():
                seen,lone=set(),{f['id'] for f in r['kills'] if f['encounterID'] in LONE}
                for q in r['who']:
                    if q['spec']==logs.SPEC[kind] and q['who'] not in seen and q['fight'] in lone and code(kind,q,shape)[1]==tree:seen.add(q['who']);pool.append((c,q))
            random.Random(2).shuffle(pool)
            name=lambda c,q:'%s/%d/%d'%(c,q['fight'],q['who'])
            pool=[(c,q) for c,q in pool if name(c,q) not in have][:max(0,most-sum(v['kind']==kind and v['tree']==tree-1 for v in have.values()))]
            for k in range(0,len(pool),6):
                if logs.spent>930:break
                part=pool[k:k+6]
                d=logs.ask('{'+''.join('%s%d:reportData{report(code:"%s"){events(fightIDs:[%d],sourceID:%d,dataType:%s,limit:10000){data}}}'%(w[0],j,c,q['fight'],q['who'],w) for j,(c,q) in enumerate(part) for w in ('DamageDone','Casts'))+' rateLimitData{pointsSpentThisHour}}')
                for j,(c,q) in enumerate(part):
                    get=lambda w:(((d.get(w+str(j)) or {}).get('report') or {}).get('events') or {}).get('data') or []
                    have[name(c,q)]={'kind':kind,'tree':tree-1,'hits':[[e['timestamp'],e['abilityGameID'],e['amount']+(e.get('absorbed') or 0),e.get('hitType'),e['targetID']] for e in get('D') if e['type']=='damage'],
                        'casts':[[e['timestamp'],e['abilityGameID'],1 if e['type']=='cast' else 0] for e in get('C') if e['sourceID']==q['who']]}
            logs.save('alone60.json',have)
            print(kind,tree,sum(v['kind']==kind and v['tree']==tree-1 for v in have.values()),'fights;',round(logs.spent),'points spent',flush=True)

PLAY='''
local A,M,db=DeltaSimAuras,DeltaSimProfiles,DeltaSimCatalog
local B,meals
-- What he wore and what a log says that he had on him.
function wear(code,gear,ench,auras)
 S.state.talentString=code
 for i=1,19 do worn39[i]=gear[i] end
 S.read(true)
 local role=S.roles.now and S.roles.now.key or nil
 B=M.copy(S.sheet)
 B.gear,B.ench,B.suffix,B.fallback,B.stones,B.buffs,B.consumes,B.autoRaid=gear,ench,{},nil,{},{},{},nil
 B.talents=DeltaSimCharacter.ParseTalentString(code)
 meals=nil
 for id in pairs(auras) do
  local key,item=A.buffs[id] or A.weaker[id],A.drinks[id]
  if A.meals[id] then meals=A.meals[id] elseif key and db.buffs[key] then B.buffs[key]=true elseif item and db.consumes[item] then B.consumes[item]=true end
 end
 return role
end
local function stats(race)
 B.race=race
 local p=M.build(B,{duration=180,durationVariation=0,target={level=63,armor=3731}})
 return not p.error and {p.strength,p.agility,p.stamina,p.intellect,p.spirit} or nil,p.error
end
-- A log names neither his people, nor the totem beside him, nor the dish: those that bring his statistics closest.
function closest(races,real)
 local dishes,had={false},{}
 for _,q in ipairs(meals or {}) do
  local x,k=db.consumes[q[2]],""
  for a,b in pairs(x and x.stats or {}) do k=k..a..b end
  if x and not had[k] then had[k]=true;dishes[#dishes+1]=q[2] end
 end
 local best,least,why
 for _,race in ipairs(races) do for _,dish in ipairs(dishes) do for _,e in ipairs({false,"strengthOfEarthTotem","strengthOfEarthTotem2"}) do for _,g in ipairs({false,"graceOfAirTotem","graceOfAirTotem2"}) do for _,pact in ipairs({false,"bloodPact"}) do
  local on={e,g,pact}
  if dish then B.consumes[dish]=true end
  for i=1,3 do if on[i] then B.buffs[on[i]]=true end end
  local s,size=nil,0
  s,why=stats(race)
  if dish then B.consumes[dish]=nil end
  for i=1,3 do if on[i] then B.buffs[on[i]]=nil end end
  if not s then return why end
  for i=1,5 do if s[i] then size=size+math.abs(real[i]-s[i]) end end
  if not least or size<least-1e-6 then best,least={race=race,dish=dish,on=on},size end
 end end end end end
 B.race=best.race;if best.dish then B.consumes[best.dish]=true end
 for i=1,3 do if best.on[i] then B.buffs[best.on[i]]=true end end
end
function ready(stones,used,poisons,windfury,dish)
 for slot,id in pairs(stones) do local item=A.stones[id];if item and db.consumes[item] and M.stoneFits(db.items[B.gear[slot]],db.consumes[item]) then B.stones[slot]=item end end
 for spell in pairs(used) do local item=A.uses[spell];if item and db.consumes[item] then B.consumes[item]=true end end
 if windfury then B.buffs.windfuryTotem=true end
 if dish then for _,q in ipairs(A.meals[%d]) do if q[1]==28 and db.consumes[q[2]] then B.consumes[q[2]]=true;break end end end
 for hand,q in pairs(poisons) do B.poisons[hand]=q end
end
function play(seconds,whole)
 if whole then local own=B.poisons;M.prepareRaid(B,true);if S.class.key=="ROGUE" then B.poisons=own end end
 local p=M.build(B,{duration=seconds,durationVariation=0,useVanishGarrote=true,target={level=63,armor=3731,sunder=true,curseOfElements=true,curseOfRecklessness=true,giftOfArthas=true,zone=16587}})
 return p.error or DeltaSimEngine.Run(p,120,5).dps
end'''%DISH
def play(kind,tree):
    role=ROLES[kind][tree];vm=advice.session(kind,role,60,'Alliance','16=17075,17=17075' if kind=='ROGUE' else '16=17182');vm.execute(PLAY);g=vm.globals();table=vm.table_from;shape=trees(vm)
    kept,have=logs.load('raids60.json'),logs.load('alone60.json');out=[];without=collections.Counter()
    for key,v in have.items():
        if v['kind']!=kind or v['tree']!=tree-1:continue
        c,f,w=key.split('/');fight=next(x for x in kept[c]['kills'] if x['id']==int(f));seconds=(fight['endTime']-fight['startTime'])/1000
        if fight['encounterID'] not in LONE:continue
        q=next(x for x in kept[c]['who'] if x['fight']==int(f) and x['who']==int(w));by=collections.Counter()
        for h in v['hits']:by[h[4]]+=h[2]
        total=sum(by.values());times=[h[0] for h in v['hits']]
        if not total or max(by.values())<.9*total or seconds<60:without['several targets, or short']+=1;continue
        if max(times)-min(times)<800*seconds:without['dead, or late']+=1;continue
        talents=code(kind,q,shape)[0]
        if not talents:without['a talent without a name']+=1;continue
        here=[(i+1,x) for i,x in enumerate(q['gear']) if x[0] and i not in (3,18)];auras={a for a,_ in q['auras']}
        who=g.wear(talents,table({i:x[0] for i,x in here}),table({i:x[1] for i,x in here if x[1]}),table({a:True for a in auras}))
        if role and who!=role:without['plays '+str(who)]+=1;continue
        why=g.closest(table(RACES),table(q['stats'][:5]))
        if why:without[why]+=1;continue
        struck=collections.Counter(h[1] for h in v['hits']);poisons={}
        if kind=='ROGUE':
            # Neither the rank nor the hand is in a log: Deadly on the off hand when both struck.
            deadly=[(DEADLY[i],n) for i,n in struck.items() if i in DEADLY];lasting=sum(n for _,n in deadly)>8;instant=sum(struck[i] for i in INSTANT)>8
            D={'kind':'DP','rank':min(r for r,_ in deadly)} if lasting else None;I={'kind':'IP','rank':6} if instant else None
            if D or I:poisons={'mh':table(I or D),'oh':table(D or I)}
        g.ready(table({i:x[2] for i,x in here if x[2]}),table({s:True for _,s,done in v['casts'] if done}),table(poisons),any(i in struck for i in WINDFURY),DISH in auras)
        mine=g.play(seconds,False);whole=g.play(seconds,True)
        if isinstance(mine,str) or isinstance(whole,str):without[str(mine)]+=1;continue
        out.append([total/seconds/mine,total/seconds/whole])
    logs.save('band60_%s_%d.json'%(kind,tree),out)
    print(kind,tree,role or '',len(out),'fights; left out',dict(without))
    for i,name in enumerate(('with what he had','with a whole raid')):
        if len(out)>=8:print('  %-18s quarter %.2f, half %.2f, three quarters %.2f, nine tenths %.2f'%(name,*st.quantiles([x[i] for x in out],n=4),st.quantiles([x[i] for x in out],n=10)[-1]))

def band():
    lines,every=[],[]
    text=lambda x:re.sub(r'^0\.','.','%g'%x)
    for kind in sorted(ROLES):
        parts=[]
        for tree in ROLES[kind]:
            out=logs.load('band60_%s_%d.json'%(kind,tree))
            if len(out)<LEAST:continue
            every+=[x[0] for x in out];row=[len(out)]+[round(v,2) for i in (0,1) for v in st.quantiles([x[i] for x in out],n=4)]
            parts.append('[%d]={%s}'%(tree,','.join(map(text,row))))
        if parts:lines.append('%s={%s}'%(kind,','.join(parts)))
    print('B.raid={'+',\n '.join(lines)+'}')
    print('%d fights; the one in the middle does %.2f of the simulation, %.0f in 100 reach it'%(len(every),st.median(every),100*sum(x>=1 for x in every)/len(every)))

def main():
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);sub=ap.add_subparsers(dest='what',required=True)
    sub.add_parser('find').add_argument('pages',type=int);sub.add_parser('read').add_argument('most',type=int)
    p=sub.add_parser('play');p.add_argument('token',type=str.upper,choices=list(ROLES));p.add_argument('tree',type=int);sub.add_parser('table')
    a=ap.parse_args()
    if a.what=='play' and a.tree not in ROLES[a.token]:ap.error('DeltaSim simulates no such tree for this class')
    if a.what=='find':find(a.pages)
    elif a.what=='read':read(a.most)
    elif a.what=='play':play(a.token,a.tree)
    else:band()
if __name__=='__main__':main()
