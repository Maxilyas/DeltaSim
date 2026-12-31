"""Compile the reference rotation of the Rogue (default.apl.json) to DeltaSim/Rotation.lua.

Ordinary Lua expressions: no loadstring, no interpretation of user code. What the talents, the known spells and
the options of a profile decide is computed once, when the profile is prepared (locals k1, k2...). A pass only
evaluates what changes during a fight, passed as arguments: an argument or an upvalue costs far less than a field.
Run alone with `python tools/rotation.py`, or through tools/generate.py."""
import json,re,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import eol
root=Path(__file__).resolve().parents[1]
src=root/'.ref/forever'
spec=src/'ui/specs/rogue/dps'
# The state that the engine passes, in this order (DeltaSim/Abilities.lua, I.look).
STATE=('t en cp left coldBlood sndUntil bfUntil markUntil exposeUntil garroteUntil ruptureUntil hemoUntil ghostUntil arUntil eluneUntil eurekaUntil '
       'bfReady arReady bloodFuryReady eluneReady eurekaReady shankReady cbReady premedReady ghostReady').split()
OPTIONS=['useSnD','backstab','stealth','ambush','expose','useVanishGarrote','ambushGhost','ambushVanish','prioSlice']
READY={13877:'bf',13750:'ar',20572:'bloodFury',1259799:'elune',1259812:'eureka',1329549:'shank',14177:'cb',14183:'premed',14278:'ghost'}
AURA={6774:'snd',13877:'bf',1325758:'mark',11198:'expose',11290:'garrote',11275:'rupture',16511:'hemo',1329326:'ghost',13750:'ar',1259799:'elune',1259812:'eureka'}
# No spell of the list goes while the global cooldown runs: each one that has none is a major cooldown, and waits for it
# (apl_actions_casting.go, majorCooldownWaits), but for the second of a sequence.
SETS={1301708:(2099,5)} # Grimstitch Armor, five pieces: Eviscerate and Death Mark cost five energy less
OPS=dict(OpGe='>=',OpLe='<=',OpLt='<',OpGt='>',OpEq='==',OpAdd='+')

class Node:
    """An expression: `text`, whether the profile alone decides it, and how it is built."""
    def __init__(self,text,static=False,kind=None,parts=()):
        self.text,self.static,self.kind,self.parts=text,static,kind,parts
def join(kind,parts):
    flat=[]
    for p in parts:
        if p:flat+=p.parts if p.kind==kind else [p]
    if len(flat)==1:return flat[0]
    return Node(None,all(p.static for p in flat),kind,flat)

class Compiler:
    def __init__(self,apl):
        self.apl,self.talent=apl,{}
        for tree in json.loads((src/'ui/sim/talents/trees/rogue.json').read_text(encoding='utf-8')):
            for t in tree['talents']:self.talent[t['spellId']]=t['fieldName'][0].upper()+t['fieldName'][1:]
        self.hoisted,self.casts,self.uses={},[],{}
        self.vars={}
        for i,v in enumerate(apl['valueVariables']):
            self.vars[v['name']]=(i,Node('c.'+OPTIONS[i],True) if i<len(OPTIONS) else self.expr(v['value']))
    # Remaining times: max(0,until-t) against a positive bound is until-t against that bound.
    def remaining(self,x):
        k,v=next(iter(x.items()))
        if k in ('dotRemainingTime','auraRemainingTime'):return AURA[v.get('auraId',v.get('spellId'))['spellId']]+'Until'
        if k=='spellTimeToReady':return READY[v['spellId']['spellId']]+'Ready'
    def compare(self,v):
        op,l,r=OPS[v['op']],v['lhs'],v['rhs']
        a,b=self.remaining(l),self.remaining(r)
        if a and b:
            assert op=='>='
            return Node(f'({b} <= t or {a}-t >= {b}-t)')
        if a:
            bound=self.expr(r);assert bound.kind=='number' and (float(bound.text)>0 or op=='<=')
            return Node(f'({a}-t {op} {bound.text})')
        if b:
            left=self.expr(l);assert op=='<' and left.text=='left'
            return Node(f'({left.text} < {b}-t)')
        x,y=self.expr(l),self.expr(r)
        return Node(f'({self.code(x)} {op} {self.code(y)})',x.static and y.static)
    def expr(self,x):
        k,v=next(iter(x.items()))
        if k=='const':
            s=v['val'];return Node(str(float(s[:-1])*60) if s.endswith('m') else s.removesuffix('s'),True,'number')
        if k=='variableRef':
            self.uses[v['name']]=self.uses.get(v['name'],0)+1
            return Node(v['name'],self.vars[v['name']][1].static,'var')
        if k in ('and','or'):return join(k,list(map(self.expr,v['vals'])))
        if k=='not':
            inner=self.expr(v['val']);return Node(None,inner.static,'not',[inner])
        if k=='cmp':return self.compare(v)
        if k=='math':
            assert v['op']=='OpAdd'
            return Node('('+' + '.join(self.code(self.expr(v[s])) for s in ('lhs','rhs'))+')')
        if k=='talentIsKnown':
            t=v['talentId'];key=self.talent[t['spellId']]
            return Node(f'(T.{key} or 0) >= {t["rank"]}' if t.get('rank') else f'T.{key} ~= nil',True)
        # The bonus of a set (item_sets_auto_gen.go): the profile counts its pieces.
        if k=='auraIsKnown':
            of,pieces=SETS[v['auraId']['spellId']]
            return Node(f'(c.profile.sets[{of}] or 0) >= {pieces}',True)
        if k in ('dotIsActive','auraIsActive'):
            id=v.get('auraId',v.get('spellId'))['spellId']
            return Node('coldBlood') if id==14177 else Node(f'(t < {AURA[id]}Until)')
        if k.startswith('spell'):
            id=v['spellId']['spellId']
            if k=='spellIsKnown':return Node(f'known[{id}]',True)
            if k=='spellCurrentCost':return Node(f'price({id})')
            if k=='spellFullCooldown':return Node({1259812:'120'}[id],True,'number')
            # Ready means within the 0.4 s when a technique can be queued (apl_values_spell.go).
            if k=='spellIsReady':return join('and',[Node(f'known[{id}]',True),Node(f'({READY[id]}Ready-t <= .4)')])
        return Node(dict(frontOfTarget='c.front',currentComboPoints='cp',currentEnergy='en',remainingTime='left',currentTime='t')[k],k=='frontOfTarget')
    def static(self,n):
        """A static expression written out in full, for a local of the prepared rotation."""
        if n.kind=='var':return self.static(self.vars[n.text][1])
        if n.kind in ('and','or'):
            parts=list(dict.fromkeys(map(self.static,n.parts)))
            return parts[0] if len(parts)==1 else '('+(' '+n.kind+' ').join(parts)+')'
        if n.kind=='not':return 'not '+self.wrap(self.static(n.parts[0]))
        return '('+n.text+')' if ' ' in n.text else n.text
    def caster(self,id):
        name='c%s'%(id if id>0 else 'Potion')
        if (name,id) not in self.casts:self.casts.append((name,id))
        return name
    def wrap(self,s):return s if s.startswith('(') or ' ' not in s else '('+s+')'
    def code(self,n):
        if n.kind=='number':return n.text
        if n.kind=='not' and n.static:return 'not '+self.wrap(self.code(n.parts[0]))
        if n.static:
            while len(n.parts)==1:n=n.parts[0]
            text=self.static(n)
            if text=='false':return text
            # A spell that the list casts by itself has a function exactly when it is known.
            if text.startswith('known[') and int(text[6:-1]) in self.alone:return self.caster(int(text[6:-1]))
            if text.startswith('(') and text.count('(')==1:text=text[1:-1]
            if text not in self.hoisted:self.hoisted[text]='k%d'%(len(self.hoisted)+1)
            return self.hoisted[text]
        if n.kind=='points':return '(cp >= '+self.code(n.parts[0])+')'
        if n.kind=='var':
            i,node=self.vars[n.text]
            if self.uses[n.text]==1:return self.code(node)
            self.dynamic.add(n.text);return 'v%d'%i
        if n.kind in ('and','or'):
            # The profile's own conditions first, as one term: nothing here has a side effect.
            fixed=[p for p in n.parts if p.static]
            if len(fixed)>1:fixed=[Node(None,True,n.kind,fixed)]
            parts=list(dict.fromkeys(map(self.code,fixed+[p for p in n.parts if not p.static])))
            return parts[0] if len(parts)==1 else '('+(' '+n.kind+' ').join(parts)+')'
        if n.kind=='not':return 'not '+self.wrap(self.code(n.parts[0]))
        return n.text
    # One line of the list: (the spells it casts, its condition, its command).
    def action(self,a):
        when=self.expr(a['condition']) if 'condition' in a else None
        if 'groupReference' in a:
            g=next(g for g in self.apl['groups'] if g['name']==a['groupReference']['groupName'])
            [(ids,inner,cmd)]=self.action(g['actions'][0]['action'])
            return [(ids,join('and',[when,inner]),cmd)]
        if 'castSpell' in a:
            spell=a['castSpell']['spellId']
            id=spell.get('spellId',spell.get('itemId',-1))
            # A condition on a spell that the character does not know is dropped (newValueSpellTimeToReady): without Adrenaline Rush,
            # Elune's Light goes as soon as it is ready.
            alone=a.get('condition',{}).get('cmp',{}).get('lhs',{}).get('spellTimeToReady')
            if alone:when=join('or',[Node(None,True,'not',[Node(f"known[{alone['spellId']['spellId']}]",True)]),when])
            # Optional player overrides keep the WoWSims rules when unset.
            if id==11300:when=self.finisher(when)
            if id==11275:
                own=join('and',[Node('c.ruptureMode==1',True),Node('(cp>=4 and t>=ruptureUntil)'),self.negated('Fight About to End'),self.negated('Expose - Prevent Other Finishers')])
                when=join('or',[join('and',[Node(None,True,'not',[Node('c.ruptureMode',True)]),when]),own])
            return [([id],when,'%s()')]
        if 'strictSequence' in a:
            seq=a['strictSequence']['actions']
            if 'waitUntil' in seq[0]:
                until=Node(None,False,'not',[self.expr(seq[0]['waitUntil']['condition'])])
                return [([],join('and',[n for n in (when,until) if n]),None)]
            ids=[q['castSpell']['spellId']['spellId'] for q in seq]
            lines=[(ids,when,'sequence(%d,%d)'%tuple(ids))]
            # WoWSims drops the unavailable racial and its readiness test from this step of the APL.
            # The remaining step still activates Adrenaline Rush under Slice and Dice.
            if ids==[1259799,13750]:lines.insert(0,([13750],join('and',[Node(None,True,'not',[Node('known[1259799]',True)]),Node('(t < sndUntil)')]),'%s()'))
            return lines
        assert 'autocastOtherCooldowns' in a,a
        return [([0],when,'cooldowns()')]
    def negated(self,name):
        return Node(None,False,'not',[self.expr({'variableRef':{'name':name}})])
    def least(self,node):
        """Five points, fewer when the profile says so: one number, the lowest that applies. A pass may read sixty locals of the
        prepared rotation, no more (Lua 5.1)."""
        steps,rest,most=[],[],None
        for p in node.parts:
            moving=[q for q in p.parts if not q.static] if p.kind=='and' else [p]
            m=len(moving)==1 and re.fullmatch(r'\(cp >= (\d)\)',moving[0].text or '')
            if not m:rest.append(p)
            elif p.kind=='and':steps.append((int(m[1]),Node(None,True,'and',[q for q in p.parts if q.static])))
            else:most=int(m[1])
        assert most and all(n<most for n,_ in steps)
        text=' or '.join([self.static(c)+' and %d'%n for n,c in sorted(steps,key=lambda s:s[0])]+[str(most)])
        return join('or',[Node(None,False,'points',[Node(text,True)])]+rest)
    def finisher(self,when):
        """evisCP replaces the combo point rule, ruptureMode 2 the wait for Rupture."""
        points=[n for n in when.parts if n.kind=='or' and any(p.text=='(cp >= 5)' for p in n.parts)]
        blades=[n for n in when.parts if n.kind=='or' and any(p.kind=='not' and p.parts[0].text=='T.SerratedBlades ~= nil' for p in n.parts)]
        assert len(points)==len(blades)==1
        self.uses['Fight About to End']+=1
        end=Node('Fight About to End',False,'var')
        own=join('or',[Node(None,False,'points',[Node('c.evisCP',True)]),Node('coldBlood'),join('and',[end,Node('(cp >= 3)')])])
        rest=[n for n in when.parts if n is not points[0] and n is not blades[0]]
        rest.append(join('or',[join('and',[Node(None,True,'not',[Node('c.evisCP',True)]),self.least(points[0])]),join('and',[Node('c.evisCP',True),own])]))
        rest.append(join('or',[Node('c.ruptureMode==2',True)]+list(blades[0].parts)))
        return join('and',rest)
    def body(self,lines,locked):
        self.dynamic=set();out=[]
        for ids,when,cmd in lines:
            fixed,parts=[],when.parts if when and when.kind=='and' else [when] if when else []
            if locked and ids and ids!=[0]:continue
            # A trinket waits for the end of the global cooldown, only an explosive goes while it runs (major_cooldown.go,
            # getFirstReadyMCD): the engine is told.
            if locked and ids==[0]:cmd='cooldowns(true)'
            single=cmd=='%s()'
            if single:
                name=self.caster(ids[0])
                fixed.append(Node(name,True));cmd=cmd%name
            elif len(ids)==2:fixed+=[Node(f'known[{i}]',True) for i in ids]
            # One local tells whether this line can ever apply to the profile.
            fixed+=[p for p in parts if p.static]
            terms=[]
            if fixed:terms.append(fixed[0].text if len(fixed)==1 and single else self.code(Node(None,True,'and',fixed)))
            terms+=[self.code(p) for p in parts if not p.static]
            if cmd:out.append('  if '+' and '.join(terms+[cmd])+' then return true end')
            else:out.append('  if '+' and '.join(terms)+' then return false end')
        # Shared conditions, in the order of the list. One can need another.
        heads,done=[],set()
        while self.dynamic-done:
            for name in sorted(self.dynamic-done,key=lambda n:self.vars[n][0]):
                i,node=self.vars[name];done.add(name);heads.append((i,'  local v%d = %s -- %s'%(i,self.code(node),name)))
        return [h for _,h in sorted(heads)]+out+['  return false']
    def lines(self):
        priority=[x for p in self.apl['priorityList'] for x in self.action(p['action'])]
        self.alone={ids[0] for ids,_,cmd in priority if cmd=='%s()'}
        free=self.body(priority,False);locked=self.body(priority,True)
        args=','.join(STATE)
        flags=['  local %s = %s'%(name,text) for text,name in self.hoisted.items()]
        return ['function DeltaSimAPL(c,cast,sequence,price,cooldowns)',' local T,known = c.talents,c.known']+[
            ' local %s = cast[%d]'%x for x in self.casts]+[f[1:] for f in flags]+[
            ' -- One pass of the priority list. True after a cast: look again.',' local function free('+args+')']+free+[' end',
            ' -- What is left of it while the global cooldown runs: an explosive.',' local function locked('+args+')']+locked+[
            ' end',' return free,locked','end']

def build():
    rev=subprocess.check_output(['git','-C',str(src),'rev-parse','HEAD'],text=True).strip()
    apl=json.loads((spec/'apls/default.apl.json').read_text(encoding='utf-8'))
    lines=Compiler(apl).lines()
    eol.write(root/'DeltaSim/Rotation.lua','-- Generated from wowsims/forever '+rev+' (MIT), tools/rotation.py\n'+'\n'.join(lines)+'\n')
if __name__=='__main__':build()
