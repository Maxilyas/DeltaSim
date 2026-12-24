"""Compile the three priority lists of the Warrior who deals damage (fury, fury_2h, arms) to DeltaSim/WarriorRotation.lua, and the
one of a Warrior alone in front of a creature, before level 60 (tools/below60/warrior.apl.json, written in the same words: a copy of
WoWSims plays it too, tools/below60/warrior.py).

Same method as tools/rotation.py: ordinary Lua expressions, what the profile decides is computed once (locals k1, k2...),
what changes during a fight comes as arguments. A pass gives back the technique to press: one number, or a stance and
the technique that waits for it (the Strict Sequence of the reference). WarriorCombat.lua presses or queues it.
Run alone with `python tools/warrior_rotation.py`."""
import json,re,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import eol
from rotation import Node,join,OPS
root=Path(__file__).resolve().parents[1]
src=root/'.ref/forever'
# The state that the engine passes, in this order (DeltaSim/WarriorCombat.lua, look).
STATE=('t soon gcd rage left execute foes form battle berserk berserkFrom react btAt wwAt msAt opAt slamAt spearAt stanceAt wishAt reckAt sweepAt '
       'bloodAt zerkAt swingsAt cdsAt potAt shoutUntil opFrom opUntil rendUntil sunders sunderUntil press mhNext mhLast ohNext casting').split()
# A technique: its cooldown, whether it starts the global cooldown, the stances it needs, its cost, whether the
# reference holds it for a look with the global cooldown over (major cooldowns), what else it needs.
class Spell:
    def __init__(self,ready=None,gcd=True,form=None,free=False,major=False,extra=None):
        self.ready,self.gcd,self.form,self.free,self.major,self.extra=ready,gcd,form,free,major,extra
BATTLE,BERSERK='form == 1','form == 3'
SPELLS={
 23894:Spell('btAt'),1680:Spell('wwAt',form=BERSERK),21553:Spell('msAt'),11585:Spell('opAt',form=BATTLE,extra='opUntil > t'),
 20662:Spell(form='form ~= 2',extra='execute'),11605:Spell('slamAt'),1310222:Spell('spearAt',form=BATTLE,free=True),
 11574:Spell(form='form ~= 3'),7373:Spell(form='form ~= 2'),11597:Spell(),11551:Spell(extra='shoutUntil-t <= 3'),
 12328:Spell('wishAt',major=True),1719:Spell('reckAt',major=True,form=BERSERK,free=True),12723:Spell('sweepAt',gcd=False,major=True,form=BATTLE),
 2687:Spell('bloodAt',gcd=False,major=True,free=True),18499:Spell('zerkAt',major=True,form=BERSERK,free=True),1329555:Spell('swingsAt',free=True),
 2457:Spell('stanceAt',gcd=False,free=True,extra='form ~= 1'),2458:Spell('stanceAt',gcd=False,free=True,extra='form ~= 3'),
 11567:Spell(gcd=False,extra='press'),20569:Spell(gcd=False,extra='press'),
 -1:Spell('potAt',gcd=False,major=True,free=True)}
# Always there at level 60: the rest depends on a talent, a weapon or a choice (c.known).
TRAINED={1680,11585,20662,11605,11574,7373,11597,11551,1719,2687,18499,2457,2458,11567,20569}
# The switches of the reference: a group that the list names or hides. The player's habits of play (c.habits).
HABITS={'Recklessness ON/OFF':'recklessness','Rend Weave ON/OFF':'rend','Hamstring Weave ON/OFF':'hamstring','Stance Dance ON/OFF':'dance',
        'Overpower Weaving':'overpower','Sunder Armor':'sunder','Sunder Armor: Refresh':'sunderKeep',
        'Berserker Stance ON/OFF':'zerk','Rend ON/OFF':'rend','Overpower ON/OFF':'overpower'}
# How long a cooldown takes and what it gives lasts, for "Can use CD multiple times".
LASTS={12328:(180,30),1719:(1800,15)}
# Pieces, racials and explosives, which the engine uses together at the first of these lines.
OTHER={'Engineering','CD: Trinkets','CD: Racials'}

class Compiler:
    def __init__(self,name,path=None):
        """path: a list of our own, for a level that may not have learned any of these techniques yet."""
        apl=json.loads((path or src/'ui/specs/warrior/dps/apls'/(name+'.apl.json')).read_text(encoding='utf-8'))
        self.name,self.apl,self.hoisted=name,apl,{}
        self.trained=set() if path else TRAINED
        self.groups={g['name']:g for g in apl['groups']}
        self.talent={}
        for tree in json.loads((src/'ui/sim/talents/trees/warrior.json').read_text(encoding='utf-8')):
            for t in tree['talents']:self.talent[t['spellId']]=t['fieldName']
        self.vars={v['name']:v['value'] for v in apl['valueVariables']}
        self.heads,self.number={},{}
        for i,v in enumerate(apl['valueVariables']):self.number[v['name']]='v%d'%i
    def id(self,x):
        if x.get('itemId') or x.get('otherId'):return -1 if x.get('otherId') else x['itemId']
        return x['spellId']
    def known(self,id):return None if id in self.trained else Node('known[%d]'%id,True)
    # A time against a bound, without max(0, ...): every bound here is above zero or compared from below.
    def time(self,x):
        """The moment that a duration of the list counts to, or None."""
        k,v=next(iter(x.items()))
        if k=='spellTimeToReady':return SPELLS[self.id(v['spellId'])].ready
        if k=='auraRemainingTime':return {1282733:'opUntil',11597:'sunderUntil',11551:'shoutUntil'}[v['auraId']['spellId']]
        if k=='dotRemainingTime':return 'rendUntil'
        if k=='gcdTimeToReady':return 'gcd'
        if k=='autoTimeToNext':return {'MeleeAuto':'min(mhNext,ohNext)','MainHandAuto':'mhNext'}[v['autoType']]
    def expr(self,x):
        k,v=next((k,v) for k,v in x.items() if k!='uuid')
        if k=='const':
            s=v['val'];return Node('%g'%(float(s[:-2])/1000) if s.endswith('ms') else s.removesuffix('s'),True,'number')
        if k=='variableRef':
            node=self.expr(self.vars[v['name']])
            return node if node.static or v['name'] not in self.shared else Node(v['name'],False,'var')
        if k in ('and','or'):return join(k,[n for n in map(self.expr,v['vals']) if n and not (k=='or' and n.text=='false')])
        if k=='not':
            inner=self.expr(v['val']);return Node(None,inner.static,'not',[inner])
        if k=='cmp':
            op,a,b=OPS[v['op']],self.time(v['lhs']),self.time(v['rhs'])
            if a and b:return Node(f'({a} {op} {b})')
            if a:
                bound=self.expr(v['rhs']).text
                return Node(f'({a} {op} t)' if float(bound)==0 else f'({a}-t {op} {bound})')
            l,r=self.expr(v['lhs']),self.expr(v['rhs'])
            return Node(f'({l.text} {op} {r.text})',l.static and r.static)
        if k=='math':
            l,r=self.expr(v['lhs']),self.expr(v['rhs'])
            assert v['op']=='OpAdd'
            return Node(f'{l.text}+{r.text}',False,'number')
        if k=='actionGroupUsed':return Node('O.'+HABITS[v['name']],True)
        if k=='talentIsKnown':return Node('T.'+self.talent[v['talentId']['spellId']],True)
        if k=='spellIsKnown':return self.known(self.id(v['spellId']))
        if k=='auraIsKnown':return Node({10612:'c.wind',11551:'c.raidShout',25289:'c.raidShout'}[v['auraId']['spellId']],True)
        if k=='selectedPotion':return Node('c.ragePotion',True)
        if k=='targetIsMobType':return Node('c.mob == %d'%{'MobTypeDragonkin':3,'MobTypeGiant':5}[v['mobType']],True)
        if k in ('auraIsActive','auraIsInactive'):
            id,tag=v['auraId']['spellId'],v['auraId'].get('tag')
            if id==11198:return Node('c.exposed' if tag else 'false',True)
            text={2457:'battle',2458:'berserk',1282733:'opUntil > t',1719:'reckUntil > t'}[id]
            if v.get('includeReactionTime'):text+=' and t-%s >= react'%{1282733:'opFrom',2458:'berserkFrom'}[id]
            text=f'({text})' if ' ' in text else text
            return Node(text) if k=='auraIsActive' else Node(None,False,'not',[Node(text)])
        if k=='spellIsReady':return join('and',[n for n in (self.known(self.id(v['spellId'])),Node('(%s <= soon)'%SPELLS[self.id(v['spellId'])].ready)) if n])
        if k=='spellCanCast':return self.ready(self.id(v['spellId']))
        if k=='spellIsCasting':return Node('casting')
        if k=='spellCurrentCost':return Node('cost[%d]'%self.id(v['spellId']))
        if k=='spellFullCooldown':return Node('c.bloodCD')
        if k=='spellGcdHastedDuration':return Node('1.5',True,'number')
        if k=='multipleCdUsages':
            id=self.id(v['targetSpellId'])
            cd,lasts=LASTS.get(id,('120','c.potionLasts'))
            return Node(f'(left <= {lasts} or left > {cd}+{lasts}/2)' if id==-1 else f'(left <= {lasts} or left > {cd+lasts/2:g})')
        if k=='dotIsActive':return Node('(rendUntil > t)')
        if k=='gcdIsReady':return Node('(gcd <= soon)')
        if k=='auraNumStacks':return Node('sunders',False,'number')
        return Node({'currentRage':'rage','remainingTime':'left','numberTargets':'foes','isExecutePhase':'execute','inputDelay':'react','currentTime':'t','autoTimeSinceLast':'t-mhLast'}[k],False,'number')
    def ready(self,id):
        """What the technique itself asks for, the global cooldown being over or within the 0.4 s of the queue."""
        s,out=SPELLS[id],[]
        known=self.known(id)
        if known:out.append(known)
        for text in (s.extra,s.form):
            if text:out.append(Node('('+text+')' if ' ' in text else text))
        if s.major:out.append(Node('(gcd <= t)'))
        if s.ready:out.append(Node(f'({s.ready} <= soon)'))
        if not s.free:out.append(Node(f'(rage >= cost[{id}])'))
        return join('and',out)
    def static(self,n):
        if n.kind in ('and','or'):
            parts=list(dict.fromkeys(map(self.static,n.parts)))
            return parts[0] if len(parts)==1 else '('+(' '+n.kind+' ').join(parts)+')'
        if n.kind=='not':return 'not '+self.wrap(self.static(n.parts[0]))
        return '('+n.text+')' if ' ' in n.text else n.text
    def wrap(self,s):return s if s.startswith('(') or ' ' not in s else '('+s+')'
    def code(self,n):
        if n.kind=='number':return n.text
        if n.static:
            text=self.static(n)
            if text=='false':return text
            if text.startswith('(') and text.count('(')==1:text=text[1:-1]
            if text not in self.hoisted:self.hoisted[text]='k%d'%(len(self.hoisted)+1)
            return self.hoisted[text]
        if n.kind=='var':self.used.add(n.text);return self.number[n.text]
        if n.kind in ('and','or'):
            fixed=[p for p in n.parts if p.static]
            if len(fixed)>1:fixed=[Node(None,True,n.kind,fixed)]
            parts=list(dict.fromkeys(map(self.code,fixed+[p for p in n.parts if not p.static])))
            return parts[0] if len(parts)==1 else '('+(' '+n.kind+' ').join(parts)+')'
        if n.kind=='not':return 'not '+self.wrap(self.code(n.parts[0]))
        return n.text
    def actions(self,a,when=None):
        """The lines of an action: (technique or stance and technique, condition)."""
        when=join('and',[n for n in (when,self.expr(a['condition']) if a.get('condition') else None) if n])
        if 'groupReference' in a:
            name=a['groupReference']['groupName']
            if name in OTHER:return [((0,),None)]
            if name in HABITS:when=join('and',[n for n in (Node('O.'+HABITS[name],True),when) if n])
            return [line for g in self.groups[name]['actions'] if 'action' in g for line in self.actions(g['action'],when)]
        if 'castSpell' in a:
            spell=a['castSpell']['spellId'];id=self.id(spell)
            if id not in SPELLS:return []
            if id==-1:when=join('and',[n for n in (Node('c.ragePotion' if spell['otherId']=='OtherActionResourcePotion' else 'c.plainPotion',True),when) if n])
            return [((id,),when)]
        if 'strictSequence' in a:
            ids=tuple(self.id(x['castSpell']['spellId']) for x in a['strictSequence']['actions'])
            assert ids[0] in (2457,2458) and len(ids)==2
            return [(ids,when)]
        if 'autocastOtherCooldowns' in a:return [((0,),None)]
        # An empty group holds a switch and nothing else.
        assert not set(a)-{'condition','uuid'},a
        return []
    def lines(self):
        """The list, one line for each technique it can press. Hidden lines are switches that are off by default."""
        out=[]
        for p in self.apl['priorityList']:
            a=p['action']
            group=a.get('groupReference',{}).get('groupName')
            if p.get('hide') and group not in HABITS:continue
            out+=self.actions(a)
        first=next(i for i,(ids,_) in enumerate(out) if ids==(0,))
        return [x for i,x in enumerate(out) if x[0]!=(0,) or i==first]
    def body(self,lines,kind):
        self.used,out=set(),[]
        for ids,when in lines:
            s=SPELLS.get(ids[0])
            if kind=='locked' and (ids==(0,) or len(ids)>1 or s.gcd or s.major):continue
            if kind=='majors' and not (ids==(0,) or len(ids)==1 and s.major):continue
            if ids==(0,):terms=['cdsAt <= t','gcd <= t']
            else:
                need=self.ready(ids[0])
                if len(ids)>1:need=join('and',[n for n in (need,self.known(ids[1])) if n])
                node=join('and',[n for n in (when,need) if n])
                text=self.code(node)
                terms=[text[1:-1] if node.kind=='and' and not node.static and text.startswith('(') else text]
            out.append('  if '+' and '.join(terms)+' then return '+','.join(map(str,ids))+' end')
        heads=[]
        while self.used:
            name=max(self.used,key=lambda n:int(self.number[n][1:]))
            self.used.discard(name);self.shared.discard(name)
            text=self.code(self.expr(self.vars[name]));self.shared.add(name)
            heads.insert(0,'  local %s = %s -- %s'%(self.number[name],text,name))
        return heads+out
    # What `may` receives, and what it can say about a condition: the part that these decide, None for the rest.
    KNOWN={'rage','press','form','battle','foes','execute'}
    def weak(self,n):
        if n.kind in ('and','or') and not n.static:
            parts=[self.weak(p) for p in n.parts]
            if n.kind=='or' and None in parts:return None
            return join(n.kind,[p for p in parts if p]) if any(parts) else None
        if n.static:return n
        words=set(re.findall(r'\b[a-zA-Z]\w*\b',self.code(n).replace('cost[',''))) if n.kind!='var' else {'?'}
        return n if words<=self.KNOWN|{'and','or','not'} else None
    def may(self,lines):
        """A question that costs little: can anything beside the global cooldown be pressed at all? Never a wrong no."""
        out=[]
        for ids,when in lines:
            s=SPELLS.get(ids[0])
            if ids==(0,) or len(ids)>1 or s.gcd or s.major:continue
            node=self.weak(join('and',[n for n in (when,self.ready(ids[0])) if n]))
            assert node,ids
            out.append(self.code(node))
        return ['  return '+' or '.join(dict.fromkeys(out))]
    def lua(self):
        # A condition that changes and serves twice is worked out once for each pass.
        text=json.dumps(self.apl['priorityList'])+json.dumps(self.apl['groups'])
        self.shared={n for n in self.vars if text.count(json.dumps(n)[1:-1])>1}
        lines=self.lines()
        bodies=[(kind,self.body(lines,kind)) for kind in ('free','locked','majors')]
        may=self.may(lines)
        args=','.join(STATE)
        flags=[' local %s = %s'%(name,text) for text,name in self.hoisted.items()]
        out=['function lists.%s(c)'%self.name,' local T,known,O,cost = c.talents,c.known,c.habits,c.costs']+flags
        for kind,body in bodies:out+=[' local function '+kind+'('+args+')']+body+[' end']
        out+=[' local function may(rage,press,form,battle,foes,execute)']+may+[' end']
        return out+[' return free,locked,majors,may','end']

def build():
    rev=subprocess.check_output(['git','-C',str(src),'rev-parse','HEAD'],text=True).strip()
    out=['-- Generated from wowsims/forever '+rev+' (MIT), tools/warrior_rotation.py',
     '-- lists[style](c) gives four functions: the list when the global cooldown is over or ends within 0.4 s, what is left',
     '-- of it while it runs, and the major cooldowns alone. Each returns a technique, or a stance and the technique that',
     '-- needs it, or nothing. 0 stands for worn pieces, racials and explosives, -1 for the potion. The fourth one says',
     '-- whether asking the second one is worth it.',
     'local class=DeltaSimClasses.active','if not class or class.key~="WARRIOR" then return end',
     'local min=math.min','local lists={}','class.combat.rotation=lists']
    for name in ('fury','fury_2h','arms'):out+=Compiler(name).lua()
    out+=Compiler('solo',root/'tools/below60/warrior.apl.json').lua()
    eol.write(root/'DeltaSim/WarriorRotation.lua','\n'.join(out)+'\n')
if __name__=='__main__':build()
