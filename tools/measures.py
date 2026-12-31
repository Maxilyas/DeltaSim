"""Reads what players copy out of the game: the text of the logbook (docs/CARNET.md), the one of Réglages, Un souci ? with its diagnosis and
the last fights (docs/DIAGNOSTIC.md), or the saved file itself.

    python tools/measures.py measures.txt                       the diagnosis if there is one, then every class and level of the file
    python tools/measures.py DeltaSim.lua --level 20-29         the saved file of the game, some levels only
    python tools/measures.py a.txt b.txt --class ROGUE          several players together

A line of the table is one ability: what it dealt, how often it was used and what one use brought, misses included, with the
margin of that average (nineteen times out of twenty). Nothing of it is kept in this repository."""
import argparse,math,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
VERSION=1

def sheet(text):
    """level; role; pieces; talents; coatings; numbers, as Logbook.lua writes them."""
    q=text.split(';')
    if len(q)!=6:return None
    numbers={}
    for one in filter(None,q[5].split(',')):
        k,v=one.split('=',1)
        # What he carried, what he had left off: the numbers of these spells, some with an amount, or "-" for nothing.
        if k in ('on','off'):numbers[k]=v;continue
        numbers[k]=[float(x) if re.fullmatch(r'-?[\d.]+',x) else x for x in re.split(r'[/]',v)] if '/' in v else float(v)
    return dict(level=int(q[0]),role=q[1],gear={int(a):b for a,b in re.findall(r'(\d+)=([^,]+)',q[2])},talents=q[3],coats=q[4],numbers=numbers)
def fight(text,sheets,heals=False):
    """heals: what he healed, not what he struck. The saved file says it with an s."""
    if text[:1]=='s':text,heals=text[1:],True
    q=text.split(';')
    if len(q)!=10 or not q[0].isdigit() or int(q[0]) not in sheets:return None
    spells,casts={},{}
    for pet,id,total,times in re.findall(r'(p?)(\d+)=([\d.]+)(?:/(\d+))?',q[8]):
        id='p'+id if pet else int(id)
        spells[id]=float(total)
        if times:casts[id]=int(times)
    if 5019 in casts and 75 in spells:spells[5019]=spells.pop(75)+spells.get(5019,0) # the meter gives a wand the number of the shot of a Hunter
    last=q[9].split('/');swings=[int(x or 0) for x in last[:3]] # then how long he fought, and his pet, since 0.44.1
    number=lambda x:float(x) if x else None
    return dict(sheet=sheets[int(q[0])],heals=heals,level=number(q[1]),rank=q[2],creature=q[3],count=int(float(q[4] or 0)),group=int(float(q[5] or 1)),
        duration=float(q[6]),total=float(q[7]),spells=spells,casts=casts,swings=swings,busy=number(last[3]) if len(last)>3 else None,petBusy=number(last[4]) if len(last)>4 else None)
def diagnosis(text):
    """The parts of the diagnosis, {name: value}, whether fights follow it or not. None when this text has none."""
    m=re.search(r'DeltaSim-diag-(\d+); (.*?)(?:; DeltaSim-carnet-|[\r\n]|$)',text)
    if m and m[1]!='1':raise ValueError('Diagnostic d’un autre format : %s.'%m[1])
    return dict(part.split('=',1) for part in m[2].split('; ') if '=' in part) if m else None
def parse(text):
    """The fights of a text, copied from the logbook or with a diagnosis. What cannot be read is counted, never guessed."""
    m=re.search(r'DeltaSim-carnet-(\d+);([\d.]+);([A-Z]+);(\w*);(\d+)((?: [TCS]\S+)*)',text)
    if not m:raise ValueError('Aucune mesure DeltaSim dans ce texte.')
    if int(m[1])!=VERSION:raise ValueError('Mesures d’un autre format : %s.'%m[1])
    sheets,fights,lost={},[],0
    for part in m[6].split():
        if part[0]=='T':
            id,rest=part[1:].split(';',1);sheets[int(id)]=sheet(rest)
        else:
            one=fight(part[1:],sheets,part[0]=='S')
            if one and one['sheet']:fights.append(one)
            else:lost+=1
    return {'class':m[3],'race':m[4],'build':m[2],'fights':fights,'lost':lost+max(0,int(m[5])-len(fights)-lost)}
def saved(text):
    """The file of the game, WTF/Account/…/SavedVariables/DeltaSim.lua: every character that keeps its fights. It is data
    written by the client, read here without any library within its reach."""
    from lupa.lua51 import LuaRuntime
    vm=LuaRuntime(unpack_returned_tuples=True,register_eval=False,register_builtins=False)
    load=vm.eval('function(text) local f=assert(loadstring(text));local e={};setfenv(f,e);f();return e.DeltaSimDB end')
    db=load(text);out=[]
    for state in (db['characters'].values() if db and db['characters'] else ()):
        log=state['log']
        if not log or not log['rows']:continue
        sheets={int(k):sheet(v) for k,v in log['sheets'].items() if isinstance(v,str)}
        fights=[one for one in (fight(v,sheets) for v in log['rows'].values() if isinstance(v,str)) if one and one['sheet']]
        out.append({'class':state['class'] or '?','race':'','build':'','fights':fights,'lost':len(list(log['rows'].values()))-len(fights)})
    return out

def used(f,id):
    """How often this spell was used in one fight, or None for what goes off by itself. 0: the blows of both hands. 'p0' and
    the like: those of the pet, which nobody counts."""
    if id==0:return f['swings'][0]+f['swings'][1] or None
    return f['casts'].get(id) or (f['swings'][2] or None if id==75 else None)
def spells(fights):
    """{spell: total, casts, each, margin}. An average of ratios would weigh a short fight like a long one: totals are added
    first, and the margin comes from the fights left out one after the other."""
    out={}
    for id in {i for f in fights for i in f['spells']}:
        rows=[(f['spells'].get(id,0),used(f,id)) for f in fights]
        total=sum(a for a,_ in rows);timed=[(a,n) for a,n in rows if n]
        casts=sum(n for _,n in timed);one=dict(total=total,casts=casts or None,each=None,margin=None)
        if casts:
            dealt=sum(a for a,_ in timed);one['each']=dealt/casts
            left=[(dealt-a)/(casts-n) for a,n in timed if casts>n];k=len(left)
            if k>2:
                mean=sum(left)/k;one['margin']=1.96*math.sqrt((k-1)/k*sum((x-mean)**2 for x in left))
        out[id]=one
    return out
def names():
    """{spell: name} of the reference when it is installed: the addon only knows those of level 60."""
    f=ROOT/'.ref/forever/sim/core/spelldata/spells_auto_gen.go'
    if not f.exists():return {}
    return {int(a):b for a,b in re.findall(r'\{ID: (\d+), Name: "([^"]*)"',f.read_text(encoding='utf-8'))}

def main():
    p=argparse.ArgumentParser(description='Les mesures copiées depuis le jeu.');p.add_argument('files',nargs='+');p.add_argument('--class',dest='token');p.add_argument('--level',default='1-60')
    a=p.parse_args();low,high=(list(map(int,a.level.split('-')))*2)[:2]
    books=[]
    for f in a.files:
        text=Path(f).read_text(encoding='utf-8',errors='replace')
        if re.search(r'(?m)^DeltaSimDB\s*=',text):books+=saved(text);continue
        said=diagnosis(text)
        for part in (said or {}).items():print('%-9s %s'%part)
        # Who has not fought yet sends the diagnosis alone.
        if said and 'DeltaSim-carnet-' not in text:print('\nAucun combat avec ce diagnostic.')
        else:books.append(parse(text))
    # A player copies his whole logbook each time: a fight that was already read is the same line of the same outfit.
    named=names();groups={};seen=set();again=0
    for b in books:
        if b['lost']:print('%d lignes illisibles'%b['lost'],file=sys.stderr)
        for f in b['fights']:
            key=(b['class'],repr(f));again+=key in seen
            if key in seen:continue
            seen.add(key)
            if low<=f['sheet']['level']<=high and (not a.token or b['class']==a.token.upper()):groups.setdefault((b['class'],f['sheet']['role'],f['sheet']['level'],f['heals']),[]).append(f)
    if again:print('%d combats déjà lus, comptés une fois'%again,file=sys.stderr)
    for (token,role,level,heals),fights in sorted(groups.items()):
        seconds=sum(f['duration'] for f in fights);total=sum(f['total'] for f in fights)
        print('\n%s %s niveau %d : %d combats, %.0f s, %.1f %s'%(token,role,level,len(fights),seconds,total/seconds,'HPS' if heals else 'DPS'))
        for id,q in sorted(spells(fights).items(),key=lambda x:-x[1]['total']):
            pet=isinstance(id,str);n=int(id[1:]) if pet else id
            print('  %7d %-28s %5.1f %%  %5s fois  %s'%(n,(('coups des armes' if n==0 else named.get(n,'')[:18])+(' (familier)' if pet else ''))[:28],100*q['total']/total,q['casts'] or '–',
                '–' if not q['each'] else '%.1f par %s'%(q['each'],'lancer' if heals else 'coup')+(' ± %.1f'%q['margin'] if q['margin'] else '')))
if __name__=='__main__':main()
