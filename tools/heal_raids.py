"""Real Druids who healed a raid at level 60, kept beside the repository as tests/heal_druid.py plays them again: WoWSims heals nobody with their spells.

    python tools/heal_raids.py read 60      sixty of those that the pages of tools/raids.py hold, three bosses each: casts, heals, mana, buffs
    python tools/heal_raids.py save         their fights without anything that says who they are, in .ref/logs/heal_druid.json
    python tools/heal_raids.py more 50      the casts and the heals of fifty others of each role that heals, three bosses each
    python tools/heal_raids.py stand        what the meter of the game would count of them all, beside what their mana could keep up in the same
                                            fight with what they had on them: the healers of B.raid (DeltaSim/Beta.lua)

The key and the limits are those of tools/below60/logs.py: four points for a player, two for one of more. What is read stays in .ref/logs, out of the repository. No name
is ever asked for. His sheet is the one that DeltaSim makes of what he wore. A log hides three things that his own heals give away, and the ones that
bring his sheet closest to them are kept: the elixir that raises his heals, the tea, and the Spirit that a Shadow Priest gives his raid."""
import argparse,collections,json,random,statistics as st,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'tools'),str(root/'tests'),str(root/'tools/below60')]
import advice,logs,raids
REFS=root/'.ref/logs/heal_druid.json'
KINDS=('Casts','Healing','Resources','Buffs','CombatantInfo')
BLOOM,INNERVATE,INSIGHT,SERENITY,TEA=1328622,29166,1299796,1291103,1249927
# What he does to the mana of others, or to his own, beside his heals.
FAMILIES={'Rejuvenation':(774,1058,1430,2090,2091,3627,8910,9839,9840,9841,25299),'Regrowth':(8936,8938,8939,8940,8941,9750,9856,9857,9858),'Healing Touch':(5185,5186,5187,5188,5189,6778,8903,9758,9888,9889,25297),
    'Wild Growth':(408120,1238214,1238215),'Swiftmend':(18562,),'Tranquility':(740,8918,9862,9863)}
NAME={i:name for name,ids in FAMILIES.items() for i in ids}
def healers(shape,kind='DRUID',tree=3):
    """One character of each report whose points are in that tree; the same talents and nearly the same pieces are the same person."""
    seen,out=collections.defaultdict(list),[]
    for code,x in sorted(logs.load('raids60.json').items(),key=lambda x:x[1]['at'] if x[1] else 0):
        for q in x['who'] if x else ():
            if q['spec']!=logs.SPEC[kind] or raids.code(kind,q,shape)[1]!=tree:continue
            pieces={g[0] for g in q['gear'] if g[0]};key=str(sorted(q['talents']))
            if any(len(pieces&o)>=13 for o in seen[key]):continue
            seen[key].append(pieces)
            good=[k['id'] for k in x['kills'] if 60<=(k['endTime']-k['startTime'])/1000<=420 and (k.get('size') or 0)>=10]
            if len(good)>=3:random.Random(code).shuffle(good);out.append(dict(code=code,who=q['who'],fights=sorted(good[:3])))
    random.Random(11).shuffle(out)
    return list({r['code']:r for r in reversed(out)}.values())
def read(most):
    kept=logs.load('healers60.json') or []
    for r in healers(raids.trees(advice.session('DRUID','restoration',60))):
        if len(kept)>=most or logs.spent>930:break
        if any(k['code']==r['code'] for k in kept):continue
        n=[len(logs.events(r['code'],r['fights'],w,r['who'])) for w in KINDS]
        if n[0]>=40 and n[1]>=100:kept.append(r);logs.save('healers60.json',kept)
        print(len(kept),'Druids,',round(logs.spent),'points spent',flush=True)
# The trees that heal. Prayer of Mending, Light's Vigil and the others need no name here: the meter counts whatever a healer gives.
ROLES={('DRUID',3):'restoration',('SHAMAN',3):'restoration',('PRIEST',1):'disc',('PRIEST',2):'holy',('PALADIN',1):'holy'}
def more(most):
    kept=logs.load('healers60_all.json') or []
    for (kind,tree),role in ROLES.items():
        have=[r for r in kept if (r['kind'],r['tree'])==(kind,tree)]
        for r in healers(raids.trees(advice.session(kind,role,60)),kind,tree):
            if len(have)>=most or logs.spent>930:break
            if any(k['code']==r['code'] for k in have):continue
            n=[len(logs.events(r['code'],r['fights'],w,r['who'])) for w in KINDS[:2]]
            if n[0]>=30 and n[1]>=60:have.append(dict(r,kind=kind,tree=tree));kept.append(have[-1]);logs.save('healers60_all.json',kept)
        print(kind,role,len(have),'players,',round(logs.spent),'points spent',flush=True)
HOLD=raids.PLAY+r'''
function hold(seconds,used)
 local b=M.copy(B);b.options=b.options or {};b.options.group=5
 for item in pairs(used) do b.consumes[item]=true end
 local p=M.build(b,{duration=seconds,durationVariation=0})
 if p.error then return p.error end
 p.durationVariation=0
 return DeltaSimEngine.Run(p,60,5).dps
end'''
def stand():
    """Who was there from one end to the other, on a boss of one to seven minutes with ten people at least."""
    raid=logs.load('raids60.json')
    for (kind,tree),role in ROLES.items():
        vm=advice.session(kind,role,60,'Alliance','16=17182');vm.execute(HOLD);g,table=vm.globals(),vm.table_from;shape=raids.trees(vm);uses=g.DeltaSimAuras.uses;rows=[];who=set()
        for r in logs.load('healers60_all.json'):
            if (r['kind'],r['tree'])!=(kind,tree):continue
            q=next(x for x in raid[r['code']]['who'] if x['who']==r['who']);code=raids.code(kind,q,shape)[0]
            if not code:continue
            gear=[(i+1,x) for i,x in enumerate(q['gear']) if x[0] and i not in (3,18)];auras={a for a,_ in q['auras']}
            g.wear(code,table({i:x[0] for i,x in gear}),table({i:x[1] for i,x in gear if x[1]}),table({a:True for a in auras}))
            if g.closest(table(raids.RACES),table(q['stats'][:5])):continue
            g.ready(table({i:x[2] for i,x in gear if x[2]}),table({}),table({}),False,raids.DISH in auras)
            C,H=(logs.events(r['code'],r['fights'],w,r['who']) for w in KINDS[:2])
            for f in r['fights']:
                k=next(x for x in raid[r['code']]['kills'] if x['id']==f);seconds=(k['endTime']-k['startTime'])/1000
                cast=[e for e in C if e['fight']==f and e['type']=='cast' and e['sourceID']==r['who']];heal=[e for e in H if e['fight']==f and e['sourceID']==r['who'] and 'amount' in e]
                if not cast or not heal or cast[-1]['timestamp']-cast[0]['timestamp']<800*seconds:continue
                top=g.hold(seconds,table({uses[e['abilityGameID']]:True for e in cast if uses[e['abilityGameID']]}))
                if isinstance(top,str):continue
                useful,over=sum(e['amount'] for e in heal),sum(e.get('overheal') or 0 for e in heal);rows.append((useful/seconds/top,over/(useful+over)));who.add((r['code'],r['who']))
        a,b=(st.quantiles([x[i] for x in rows],n=4) for i in (0,1))
        print('%s %s: {%s}'%(kind,role,','.join([str(len(rows))]+[('%.2f'%v).lstrip('0').rstrip('0') for v in (*a,b[0],b[2])])),len(who),'players')
SHEET=raids.PLAY+r'''
function sheet(power,spirit,tea)
 if tea then for _,q in ipairs(A.meals[%d]) do B.consumes[q[2] ]=nil end;B.consumes[249870]=true end
 local best,least
 for _,elixir in ipairs({false,true}) do for _,dark in ipairs({false,true}) do
  B.consumes[250333],B.buffs.darkInspiration=elixir or nil,dark or nil
  local p=M.build(B,{duration=180,durationVariation=0})
  if p.error then return p.error end
  local size=math.abs(p.sp/power-1)+(spirit and math.abs(p.spirit/spirit-1) or 0)+(elixir and .001 or 0)+(dark and .001 or 0)
  if not least or size<least then best,least={elixir,dark},size end
 end end
 B.consumes[250333],B.buffs.darkInspiration=best[1] or nil,best[2] or nil
 -- What a blessing and a totem give is in the log, one by one.
 B.buffs.greaterBlessingOfWisdom,B.buffs.manaSpringTotem=nil,nil
 local p=M.build(B,{duration=180,durationVariation=0})
 return p.sp,p.spirit,p.spellCrit,p.castingRegen,p.mp5,p.mana,B.gear[18] or 0
end'''%TEA
def fight(f,talents,info,pages,g,table):
    """One fight in his own words: [thousandths of a second, spell, whom or how many, free]."""
    C,H,R,B=(sorted((e for e in pages[w] if e['fight']==f),key=lambda e:e['timestamp']) for w in KINDS[:4]);H=[e for e in H if e['type']=='heal']
    mine=[e for e in C if e['type']=='cast' and e.get('resourceActor')==1 and any(x['type']==0 for x in e.get('classResources') or [])]
    if len(mine)<8:return
    bar=lambda e:next(x for x in e['classResources'] if x['type']==0)
    start=min(e['timestamp'] for e in C+H);at=lambda e:e['timestamp']-start;full=lambda e:e['amount']+e.get('overheal',0)+e.get('absorbed',0)
    who={};casts,cast=[],collections.defaultdict(list)
    for e in mine:
        name=NAME.get(e['abilityGameID']);cost=bar(e).get('cost') or 0
        if not name:
            if cost and e['abilityGameID']!=INNERVATE:casts.append([at(e),0,-cost])
            continue
        person=who.setdefault(e.get('targetID'),len(who)+1)
        if name=='Wild Growth':person=len({h['targetID'] for h in H if h['abilityGameID']==e['abilityGameID'] and 0<h['timestamp']-e['timestamp']<7600})
        casts.append([at(e),e['abilityGameID'],person,0 if cost else 1]);cast[name,e.get('targetID')].append(e['timestamp'])
    # What was cast before the fight still heals in it: neither side counts it. A bloom comes from one or the other.
    lasts={'Rejuvenation':15200,'Regrowth':27200};real=collections.defaultdict(int)
    def his(name,e,span):return any(-50<=e['timestamp']-t<=span for t in cast[name,e['targetID']])
    for e in H:
        name=NAME.get(e['abilityGameID'])
        if e['abilityGameID']==BLOOM:
            if any(his(w,e,span) for w,span in lasts.items()):real['Bloom']+=full(e)
        elif name and (name not in lasts or his(name,e,lasts[name])):real[name]+=full(e)
    # His healing power, from the ticks of a last rank that were not critical, and his Spirit, from his blooms.
    rank=lambda t:talents.get(t,0);bonus=(1+.02*rank('giftOfNature'))*(1+.02*rank('genesis'))*(1+.05*rank('improvedRejuvenation'));tick={9841:161,9840:124,9839:94}
    power=[(full(e)/bonus-tick[e['abilityGameID']])/.2 for e in H if e['abilityGameID'] in tick and e.get('tick') and e.get('hitType')==1]
    spirit=[full(e) for e in H if e['abilityGameID']==BLOOM and e.get('hitType')==1]
    if len(power)<10:return
    sheet=g.sheet(st.median(power),st.median(spirit) if len(spirit)>4 else None,any(a['ability']==TEA for a in info['auras']))
    if isinstance(sheet,str):return
    # The mana that others, potions and pieces gave him, his Innervate and what raised his Spirit for a while.
    gains=[[at(e),0,e['resourceChange']] for e in R if e['type']=='resourcechange' and e.get('resourceChangeType')==0 and e['targetID']==info['sourceID']]
    for e in B:
        way={'applybuff':1,'removebuff':-1}.get(e['type'])
        if way and e['targetID']==info['sourceID'] and (e['abilityGameID'] in (INSIGHT,SERENITY) or e['abilityGameID']==INNERVATE and way==1):gains.append([at(e),{INNERVATE:1,INSIGHT:2,SERENITY:3}[e['abilityGameID']],way])
    # Between two of his casts, all that he was given is one gain.
    short=[]
    for x in sorted(casts+gains,key=lambda x:x[0]):
        if x[1]==0<x[2] and short and short[-1][1]==0<short[-1][2]:short[-1]=[x[0],0,short[-1][2]+x[2]]
        else:short.append(x)
    first,last=mine[0],[e for e in mine if e['abilityGameID'] in NAME][-1]
    return dict(seconds=round((max(e['timestamp'] for e in C+H)-start)/1000,1),people=len(who),sheet=[round(x,4) for x in sheet[:6]]+[int(sheet[6])],power=round(st.median(power)),spirit=round(st.median(spirit)) if len(spirit)>4 else None,
        real=dict(real),mana=[at(first),bar(first)['amount'],at(last),bar(last)['amount'],bar(first)['max']],casts=short)
def save():
    vm=advice.session('DRUID','restoration',60,'Alliance','16=17182');vm.execute(SHEET);g,table=vm.globals(),vm.table_from;shape=raids.trees(vm);out=[];aside=collections.Counter()
    for n,r in enumerate(logs.load('healers60.json')):
        pages={w:logs.events(r['code'],r['fights'],w,r['who']) for w in KINDS};info={e['fight']:e for e in pages['CombatantInfo']}
        for f in r['fights']:
            e=info.get(f)
            if not e:aside['no sheet in the log']+=1;continue
            gear=[(i+1,[x['id'],x.get('permanentEnchant'),x.get('temporaryEnchant')]) for i,x in enumerate(e['gear']) if x['id'] and i not in (3,18)]
            q=dict(talents=[[t['id'],t['rank']] for t in e['talentTree']]);code=raids.code('DRUID',q,shape)[0]
            if not code:aside['a talent without a name']+=1;continue
            auras={a['ability'] for a in e['auras']}
            g.wear(code,table({i:x[0] for i,x in gear}),table({i:x[1] for i,x in gear if x[1]}),table({a:True for a in auras}))
            why=g.closest(table(raids.RACES),table([e[w] for w in ('strength','agility','stamina','intellect','spirit')]))
            if why:aside[why]+=1;continue
            g.ready(table({i:x[2] for i,x in gear if x[2]}),table({}),table({}),False,raids.DISH in auras)
            row=fight(f,{logs.NAMES['DRUID'].get(str(i),i):v for i,v in q['talents']},e,pages,g,table)
            if row:out.append(dict(who=n,talents=code,**row))
            else:aside['too little to read']+=1
    REFS.write_text('[\n'+',\n'.join(json.dumps(x,separators=(',',':')) for x in out)+'\n]\n',encoding='utf8',newline='\n')
    print(len(out),'fights of',len({x['who'] for x in out}),'Druids; left out',dict(aside))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);sub=ap.add_subparsers(dest='what',required=True)
    for name in ('read','more'):sub.add_parser(name).add_argument('most',type=int)
    sub.add_parser('save');sub.add_parser('stand');a=ap.parse_args()
    {'read':lambda:read(a.most),'more':lambda:more(a.most),'save':save,'stand':stand}[a.what]()
