"""Characters drawn by lot, here and in WoWSims Forever: an outfit that nobody chose, its enchants, a group, drinks, an enemy.
The usual comparisons hold chosen cases; this one looks for what they do not see.

    python tests/any_check.py [ROGUE ... SHAMAN.enhancement] [40]   that many characters a class, the gaps, the widest first
    python tests/any_check.py HUNTER --from=101 --trials=2000       other characters, more fights
    python tests/any_check.py HUNTER --one=17                       one of them, source by source
    python tests/any_check.py --change=0.1                          fewer pieces changed at once
    python tests/any_check.py PALADIN --only=level,count            nothing else drawn: gear, enchants, buffs, food, stones, race,
                                                                    level, armor, mob, debuffs, count, length
    python tests/any_check.py HUNTER --jit --trials=20000           faster, for a small gap: a few last digits differ from Lua 5.1
    python tests/any_check.py ROGUE --odd --swaps=1                 talents that no guide advises, any weapon, and what one other
                                                                    piece changes, on both sides
    python tests/any_check.py SHAMAN --each --build=1 --talent=..   each talent alone, taken or left, on a build of the page
    ... --seconds=45 --count=4                                      the same length and as many targets for everybody
    ... --habit=noChain,spam:2 --list=/path/name                    a habit of the workshop here, another list of priorities there

The bench is tools/any_bench.go, the text it reads is the one that the player copies (X.fight, Exchange.lua)."""
import json,os,statistics as st,subprocess,sys
from pathlib import Path
import modules,ui
ROOT=Path(__file__).resolve().parents[1]
CLASSES=('ROGUE','HUNTER','PALADIN','WARRIOR','MAGE','PRIEST','WARLOCK','SHAMAN','DRUID','SHAMAN.enhancement','DRUID.cat')
def load(token,jit=False):
    if jit:
        from lupa.luajit21 import LuaRuntime
        modules.LuaRuntime=LuaRuntime
    vm=modules.load(token)
    vm.execute(ui.read('tests/any_cases.lua'),name='tests/any_cases.lua')
    return vm
def reference(list_,trials,word):
    """What the reference makes of these texts."""
    folder=ROOT/'.ref/any';folder.mkdir(parents=True,exist_ok=True)
    asked,got=folder/(word+'.json'),folder/(word+'.out.json')
    asked.write_text(json.dumps(list_),encoding='utf-8')
    bench=os.getenv('ANY_BENCH') or str(ROOT/'.ref/bin/any_bench')
    subprocess.run([bench],cwd=ROOT/'.ref/forever',env=dict(os.environ,RS_TRIALS=str(trials),RS_LIST=str(asked),RS_OUT=str(got)),check=True,capture_output=True)
    return json.loads(got.read_text(encoding='utf-8'))
def detail(r,x,seconds):
    """Each source on both sides: casts, DPS, blows that land with the share of critical strikes, and what one deals."""
    def line(name,casts,dps,lands,crits,ticks,tickCrits):
        n=lands+ticks
        return '%-26s %6.1f %7.1f DPS  %6.2f coups %5.1f %%  %6.2f battements %5.1f %%  %8.1f chacun'%(name[:26],casts,dps,lands,100*crits/max(lands,1e-9),ticks,100*tickCrits/max(ticks,1e-9),dps*seconds/max(n,1e-9))
    for name,a in sorted(r.abilities.items(),key=lambda q:-q[1].dps):
        if a.dps>.3:print('ici  '+line(name,a.casts,a.dps,a.hits+a.crits+a.glance,a.crits,0,0)+(' (battements %.1f)'%a.ticks if a.ticks else ''))
    for name,v in sorted(x['Actions'].items(),key=lambda q:-q[1][1]):
        if v[1]>.3:print('là   '+line(name.replace('other_id:OtherAction',''),v[0],v[1],v[2],v[3],v[4],v[5]))
def check(token,count,options):
    vm=load(token,options.get('jit'));C=vm.globals().anyCases
    if options.get('only'):C.only=vm.table_from({w:True for w in str(options['only']).split(',')})
    if options.get('habit'):C.habits=vm.table_from({w.split(':')[0]:(w.split(':')+[True])[1] for w in str(options['habit']).split(',')})
    for word in('seconds','count'):
        if options.get(word):C[word]=int(options[word])
    C.odd=bool(options.get('odd'));swaps=int(options.get('swaps') or 0)
    trials=int(options.get('trials') or 1000);change=float(options.get('change') or .33)
    k=int(options.get('one') or options.get('from') or 1);wanted=1 if options.get('one') else count
    cases=[]
    while len(cases)<wanted and k<10000:
        got=C.text(k,change)
        if got and got[0]:cases.append((k,got[0],got[1]))
        k+=1
    turned=[]
    for turn in range(1,swaps+1):
        C.turn=turn
        for k,_,_ in cases:
            got=C.text(k,change)
            if got and got[0]:turned.append((k,turn,got[0],got[1]))
        C.turn=None
    refs=reference([dict(Token=token.split('.')[0],Style=s,Text=t,List=options.get('list') or '') for *_,t,s in cases+turned],trials,token)
    refs,others=refs[:len(cases)],refs[len(cases):]
    rows=[]
    for (k,text,style),x in zip(cases,refs):
        if x['Error']:print('%s %d %s: the reference stops: %s'%(token,k,style,x['Error'][:300]));rows.append((99,k,style,0,0));continue
        r,p,b,d=C.run(k,trials,change)
        error=100*(r.dps/x['DPS']-1);noise=196*(x['SD']**2/trials+r.stdev**2/trials)**.5/x['DPS']
        rows.append((error,k,style,r.dps,x['DPS'],noise))
        if options.get('one'):
            print(C.words(k,change));print(text)
            print('here %.1f, there %.1f, %+.2f %% ± %.2f'%(r.dps,x['DPS'],error,noise))
            detail(r,x,d.duration or 180)
            print('mana there:',{n:(round(v[0],1),round(v[1])) for n,v in sorted(x['Mana'].items(),key=lambda q:-abs(q[1][1])) if abs(v[1])>1})
            print('stats there:',{i:round(v,1) for i,v in enumerate(x['Stats']) if v});print('pseudo there:',{i:round(v,2) for i,v in enumerate(x['Pseudo']) if v})
            print('here: ap %s rap %s crit %s hit %s sp %s spellCrit %s spellHit %s mana %s haste %s'%tuple(p[w] if not isinstance(p[w],float) else round(p[w],3) for w in ('ap','rap','crit','hit','sp','spellCrit','spellHit','mana','hasteMult')))
    # What the other piece changes, here and there. It is what the player reads.
    shifts=[]
    for (k,turn,text,style),x in zip(turned,others):
        first=next((r for r in rows if r[1]==k and len(r)==6),None)
        if not first or x['Error']:continue
        C.turn=turn;r,p,b,d=C.run(k,trials,change);slot,old,new=(C.turned[j] for j in (1,2,3));C.turn=None
        there=refs[[c[0] for c in cases].index(k)]
        name=vm.globals().DeltaSimCatalog['items']
        shifts.append((r.dps-first[3]-x['DPS']+first[4],1.96*((x['SD']**2+there['SD']**2)/trials)**.5,k,style,r.dps-first[3],x['DPS']-first[4],'%d: %s -> %s'%(slot,name[old].name,name[new].name)))
    good=[r for r in rows if len(r)==6]
    if options.get('one') or not good:return rows
    print('%s: %d characters, mean gap %.2f %%, %d beyond the noise and 1 %%, noise %.2f %%'%(token,len(good),st.mean(abs(r[0]) for r in good),sum(abs(r[0])>max(1,r[5]) for r in good),st.mean(r[5] for r in good)))
    for r in sorted(good,key=lambda r:-abs(r[0]))[:int(options.get('show') or 6)]:
        if abs(r[0])>max(.8,r[5]):print('  %+5.2f %% ± %.2f  n° %d %s  %.1f contre %.1f  %s'%(r[0],r[5],r[1],r[2],r[3],r[4],C.words(r[1],change)[:420]))
    if shifts:
        print('  a piece changed: %d, mean error %.2f DPS, noise %.2f, worth %.1f'%(len(shifts),st.mean(abs(r[0]) for r in shifts),st.mean(r[1] for r in shifts),st.mean(abs(r[5]) for r in shifts)))
        for r in sorted(shifts,key=lambda r:-abs(r[0]))[:int(options.get('show') or 6)]:
            if abs(r[0])>max(1,r[1]):print('  %+6.1f DPS ± %.1f  n° %d %s  %+.1f contre %+.1f  %s'%r)
    return rows
def each(token,options):
    """Each talent alone, in each way to fight of the class: taken when the build of the page leaves it, left when it has it.
    A talent that changes nothing gives the same fights again, to the last digit: a short series says which ones count on either side."""
    vm=load(token,options.get('jit'));C=vm.globals().anyCases;trials=int(options.get('trials') or 1000);seconds=int(options.get('seconds') or 180);foes=int(options.get('count') or 0) or None
    trees=vm.globals().DeltaSimData.talentTrees;keys=[(v.key,v.max) for t in trees.values() for v in t.talents.values()]
    run=vm.globals().DeltaSimEngine.Run;rows=[]
    ask=lambda cases,n,word:reference([dict(Token=token.split('.')[0],Style=g[1],Text=g[0],List=options.get('list') or '') for _,g in cases],n,'%s-each-%s'%(token,word))
    for j in [int(x) for x in str(options['build']).split(',')] if options.get('build') else range(1,len(list(C.builds.values()))+1,2):
        got=C.each(j,None,0,seconds,foes)
        if not got or not got[0]:continue
        own=vm.globals().DeltaSimProfiles.preset(C.builds[j],True,'Human').talents
        cases=[('',got)]
        for key,most in keys:
            if options.get('talent') and key not in str(options['talent']).split(','):continue
            got=C.each(j,key,0 if own[key] else most,seconds,foes)
            if got and got[0]:cases.append((('-' if own[key] else '+')+key,got))
        there=[x['DPS'] if not x['Error'] else x['Error'] for x in ask(cases,60,'short')];here=[run(g[2],60,j).dps for _,g in cases]
        for (word,g),x in zip(cases,there):
            if isinstance(x,str):print('%s %s %s: the reference stops: %s'%(token,g[1],word,x[:200]))
        kept=[i for i,x in enumerate(there) if not isinstance(x,str) and (i==0 or x!=there[0] or here[i]!=here[0])]
        cases=[(w,g,not i or there[i]!=there[0],not i or here[i]!=here[0]) for i,(w,g) in enumerate(cases) if i in kept]
        refs=ask([c[:2] for c in cases],trials,'long');dps=[run(g[2],trials,j).dps for _,g,*_ in cases]
        for (word,g,far,near),x,own_ in zip(cases,refs,dps):
            noise=1.96*((x['SD']**2+refs[0]['SD']**2)*1.2/trials)**.5
            rows.append((own_-dps[0]-(x['DPS']-refs[0]['DPS']),noise,g[1],word or 'the build itself',own_-dps[0],x['DPS']-refs[0]['DPS'],100*(own_/x['DPS']-1),x['DPS'],'' if far and near else 'NOTHING THERE' if near else 'NOTHING HERE'))
    print('%s: %d talents that count, mean error %.2f DPS, noise %.2f'%(token,len(rows),st.mean(abs(r[0]) for r in rows),st.mean(r[1] for r in rows)))
    for r in sorted(rows,key=lambda r:-abs(r[0])):
        if abs(r[0])>max(.7,r[1]) or abs(r[6])>.6 or r[8]:print('  %+6.1f DPS ± %.1f  %s %-28s %+.1f contre %+.1f  (%+.2f %% de %.0f) %s'%r)
    return rows
if __name__=='__main__':
    words=[a for a in sys.argv[1:] if not a.startswith('--')];options={a[2:].split('=')[0]:a.split('=',1)[1] if '=' in a else True for a in sys.argv[1:] if a.startswith('--')}
    count=next((int(a) for a in words if a.isdigit()),40)
    for token in [a for a in words if not a.isdigit()] or CLASSES[:9]:each(token,options) if options.get('each') else check(token,count,options)
