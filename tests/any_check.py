"""Characters drawn by lot, here and in WoWSims Forever: an outfit that nobody chose, its enchants, a group, drinks, an enemy.
The usual comparisons hold chosen cases; this one looks for what they do not see.

    python tests/any_check.py [ROGUE ... SHAMAN.enhancement] [40]   that many characters a class, the gaps, the widest first
    python tests/any_check.py HUNTER --from=101 --trials=2000       other characters, more fights
    python tests/any_check.py HUNTER --one=17                       one of them, source by source
    python tests/any_check.py --change=0.1                          fewer pieces changed at once
    python tests/any_check.py PALADIN --only=level,count            nothing else drawn: gear, enchants, buffs, food, stones, race,
                                                                    level, armor, mob, debuffs, count, length

The bench is tools/any_bench.go, the text it reads is the one that the player copies (X.fight, Exchange.lua)."""
import json,os,statistics as st,subprocess,sys
from pathlib import Path
import modules,ui
ROOT=Path(__file__).resolve().parents[1]
CLASSES=('ROGUE','HUNTER','PALADIN','WARRIOR','MAGE','PRIEST','WARLOCK','SHAMAN','DRUID','SHAMAN.enhancement','DRUID.cat','PRIEST.smite')
def load(token):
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
    vm=load(token);C=vm.globals().anyCases
    if options.get('only'):C.only=vm.table_from({w:True for w in str(options['only']).split(',')})
    trials=int(options.get('trials') or 1000);change=float(options.get('change') or .33)
    k=int(options.get('one') or options.get('from') or 1);wanted=1 if options.get('one') else count
    cases=[]
    while len(cases)<wanted and k<10000:
        got=C.text(k,change)
        if got and got[0]:cases.append((k,got[0],got[1]))
        k+=1
    refs=reference([dict(Token=token.split('.')[0],Style=s,Text=t) for _,t,s in cases],trials,token)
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
    good=[r for r in rows if len(r)==6]
    if options.get('one') or not good:return rows
    print('%s: %d characters, mean gap %.2f %%, %d beyond the noise and 1 %%, noise %.2f %%'%(token,len(good),st.mean(abs(r[0]) for r in good),sum(abs(r[0])>max(1,r[5]) for r in good),st.mean(r[5] for r in good)))
    for r in sorted(good,key=lambda r:-abs(r[0]))[:int(options.get('show') or 6)]:
        if abs(r[0])>max(.8,r[5]):print('  %+5.2f %% ± %.2f  n° %d %s  %.1f contre %.1f  %s'%(r[0],r[5],r[1],r[2],r[3],r[4],C.words(r[1],change)[:420]))
    return rows
if __name__=='__main__':
    words=[a for a in sys.argv[1:] if not a.startswith('--')];options={a[2:].split('=')[0]:a.split('=',1)[1] if '=' in a else True for a in sys.argv[1:] if a.startswith('--')}
    count=next((int(a) for a in words if a.isdigit()),40)
    for token in [a for a in words if not a.isdigit()] or CLASSES[:9]:check(token,count,options)
