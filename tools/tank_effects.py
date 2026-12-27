"""What pieces do for whoever is struck: DeltaSim/FoePieces.lua, for the three classes that tank.

The other tables (Items.lua, Catalog.lua, tools/warrior_effects.py) hold what a piece adds to the damage that its wearer deals. This
one adds, for a tank only, what answers a blow, what stops one, and what makes the next ones weaker or rarer. The numbers come from the
spells of the pinned reference; the lists below say which spell belongs to which piece, as it registers them
(stat_bonus_procs_auto_gen.go, stat_bonus_cds_auto_gen.go, items_armor.go, items_trinkets.go, enchants_auto_gen.go).
A defensive effect that is in none of these lists stops the generation: nothing is left out in silence."""
import json,re,sys
from gear import root,src,wears,lua,bonus as given
import eol
from warrior_effects import SPELLS,effects,value,head,tidy,SCHOOL,SETS,SET_MISSING,SET_VERSUS,SLAYER
TANKS=('WARRIOR','PALADIN','DRUID')
# piece: (what starts it, what it does). A spike does both with one spell.
BLOCKED={276742:(1308777,1308777),7726:(1293539,1293539),273293:(1292039,1292039),13375:(17495,17496),286982:(1324686,1324685),278216:(1306676,1306679),18168:(22618,22600)}
STRUCK={942:(18799,18798),7747:(7619,1293421),11861:(7617,16783),18825:(13959,16782),18826:(13959,16782),272591:(13959,16782),272838:(13959,16782),274608:(1295064,1295065),
 1168:((18815,18817),(18816,18818)),1979:(19409,18828),11810:(15594,15595),13243:(17350,17351),14557:(20847,18946),17774:(21969,21970),11302:(8397,10368)}
# Their number is the chance where they are at home, twice that of anywhere else (items_trinkets.go, halvedOutside).
HALVED={14557,11302}
WEAPON={6622:8191,18348:22850,9379:1294243,11086:11657,19019:27648,9639:13532,12582:16528,12797:16927,13218:17331}
THORNS={3475:[21142],11669:[15438],17182:[21142],18326:[1302193],18815:[23266],20517:[1300680],275649:[1297378],275833:[1297910],278506:[1307508,1307509],282080:[1312955],1204:[1325228]}
USED={1447,11811,18370,272440,274386,280060,19948,10721,13143,17759,19024,20071,20072,21115,21116,21117,21118,23558,272437}
ENCHANTS={43:(9784,9784),463:(9782,9782),1704:(16624,16624),44:(7445,7423),63:(7446,7447),8220:(1249072,1249073)}
CHILLS={1894:20005} # its rate is in Items.lua, as observed
# Gloves and a cloak that change his threat. No table of the game holds their spells: the reference writes the number (enchants.go).
def menace(code):
    return {int(id):tidy(100*float(n)-100) for id,n in re.findall(r'NewEnchantEffect\((\d+), (?:(?!NewEnchantEffect).)*?PseudoStats\.ThreatMultiplier, ([\d.]+)\)',code,re.S)}
# ---- sets, for the classes whose tank fights. What they give in armor, defense, blocking and health every five seconds is read from their
# spells (Gear.lua, F.outfit in Foe.lua). Every other step that such a class can reach is in one of these lists, in those of its blows
# (warrior_effects.py), or in those of its own (MINE): a new one stops the generation.
FIGHTS=('WARRIOR','PALADIN','DRUID')
# What a step adds to a technique of the tank: Thunder Clap in percent, Revenge in damage (sim/warrior/items.go), the milliseconds of Holy
# Shock, the mana of a Judgement (sim/paladin/item_sets.go).
SET_PLAYED={496:{5:('clap',26110)},523:{2:('revenge',28844)},2107:{5:('shock',1301694)},506:{3:('eternal',26975)}}
# What a tank would want and that nobody plays: his own heals, a few seconds of Stamina, what waits for a low life. It is said (Texts.lua, unread.*).
SET_UNREAD={163:[6],523:[8],2103:[5],2135:[4,5],528:[2,4]}
# Counted by the shared tables: procs of the weapon, skills, ratings (Items.lua, Catalog.lua).
SET_SHARED={65:[2],122:[2],123:[5],141:[3],142:[2],161:[4,5],2071:[2],2103:[4],2130:[3],2131:[2],2136:[4,5],261:[2]}
# Nothing for a tank: speed on foot, control, Intercept and the shouts that nobody waits for, taunts, energy, mana, spells, creatures of a caster.
SET_IDLE={1:[2],81:[2,4],121:[3],122:[3],142:[3],162:[4,5],181:[4,5],182:[4,5],183:[4,5],184:[4,5],185:[4],186:[4,5],187:[4,5],188:[4],189:[4],241:[2],281:[4],
 282:[4],321:[4],401:[4],402:[3],475:[3,5],505:[3],528:[6,8],544:[4],1673:[5],2082:[4],2083:[3],2084:[4],2085:[3],2086:[4],2087:[3],2106:[3,4],2107:[3],2108:[3,5],383:[3],384:[3],441:[3],474:[3],490:[3],492:[3],495:[3],523:[4],537:[4],545:[4],1778:[5],381:[4],382:[4],397:[3],398:[3],479:[5],493:[5],494:[3],521:[2,4,6,8],539:[4],551:[4],1667:[5],
 2076:[3],2077:[3],2078:[3],2079:[3],2080:[4],2081:[4],2112:[3,5],2113:[3],2114:[3,4,5],2115:[3,5],2102:[3],2103:[3],2130:[2],2132:[2],2133:[4,5],2134:[4,5]}
# What a class whose engine has no table of sets of its own takes from here instead of warrior_effects.py. procs: what a step sets off, None
# when Items.lua holds it. stats: a rating. versus: attack power against one kind of creature. unread: as above, for him alone. read: his
# spells look at the step themselves (PaladinCombat.lua, DruidBear.lua). heard: what his engine already takes from the shared tables.
MINE=dict(PALADIN=dict(procs={1:[4],65:[2],123:[3],124:[3],141:[3],142:[2],161:[4],2071:[2],2130:[3]},stats={123:{5:'cr'},2108:{4:'er'}},versus={161:[3],163:[3]},
 unread={163:[4],261:[4],2131:[2],2136:[4],533:[3],534:[3],535:[3],536:[3]},read={188:[5],1673:[4],2106:[5]}),
 DRUID=dict(procs={},stats={},versus={},unread={261:[4],534:[3],536:[3],2113:[5]},read={185:[5],479:[3],1667:[4]},
 heard={65:[2],141:[3],142:[2],161:[3,4],2071:[2],2113:[4],2115:[4],2130:[3],2131:[2]}))
# Nothing for the one: rage, daggers, the spells of the other.
OTHERS=dict(WARRIOR={188:[5],124:[3],185:[5]},PALADIN={189:[5],161:[5],185:[5]},DRUID={161:[5],2136:[4]})
# So many points in a hundred more or less threat on all that he does.
THREAT={278540:1292683,279493:1292684,13959:1298501,14576:1298501,18308:1298505,278299:1298505,278929:1298502}
# Known and not counted: his health for a while, thorns for a while, a rate that the reference does not know, less than he can use.
UNREAD={13966,19341,13164,21488,12532,5443,7960,19169,12469,5197,6907,273842,273046,274430,12628,7939,13955,12641}
# What gives him health: no fight counts a heal, his own no more than those of the others.
HEALS={833,1713,4262,6660,8346,10750,11923,12790,13361,13505,16768,18637,19287,20130,275645,278250,278476,280065}
UNREAD|=HEALS
# A tank never presses what takes his threat away; the others stop spells alone, need a place, or do nothing for him.
IDLE={21647,23001,2802,8367,10543,18047,18340,282778,10418,15867,15873,23042,18351,22191,9509,18706,191312,21119,21120,280074,273824,1489,6629,273839}
# Of one class alone: what its engine reads by the number of the piece, what wakes mana, and what it lacks.
PROPER=dict(PALADIN=dict(unread={22401,23201,274290},mana={274651:(1294668,1294666)},times={279247:('shieldValue','holyShieldBlockValueMultiplier')}),DRUID=dict(unread=set(),mana={},times={}))
ALONE={id for own in PROPER.values() for rows in own.values() for id in rows}
KNOWN=set(BLOCKED)|set(STRUCK)|set(WEAPON)|set(THORNS)|USED|set(THREAT)|UNREAD|IDLE|ALONE
DEFENSIVE={'A_SCHOOL_ABSORB','A_MOD_DODGE_PERCENT','A_MOD_PARRY_PERCENT','A_MOD_BLOCK_PERCENT','A_MOD_SHIELD_BLOCKVALUE','A_DAMAGE_SHIELD','A_MOD_DAMAGE_PERCENT_TAKEN','A_MOD_INCREASE_HEALTH_2','A_MOD_THREAT','A_DAMAGE_IMMUNITY','A_SCHOOL_IMMUNITY','A_PERIODIC_HEAL','A_MOD_REGEN','E_HEAL'}
def lasts(id):return tidy(value(head(id),'DurationMs')/1000)
def named(id):return re.search(r'Name: "([^"]*)"',head(id))[1]
def hit(id):
    """The damage of a spell. Without a defense type it always lands and never crits; one of the magic type rolls as a spell does."""
    line=next(l for k,a,l in effects(id) if k in ('E_SCHOOL_DAMAGE','E_HEALTH_LEECH') or a in ('A_PROC_TRIGGER_DAMAGE','A_DAMAGE_SHIELD'))
    base,half,kind=value(line,'BasePoints'),value(line,'Variance')/2,value(head(id),'DefenseType')
    row=dict(kind='damage',school=SCHOOL[int(value(head(id),'School'))],min=tidy(base*(1-half)),max=tidy(base*(1+half)))
    if kind==1:row.update(magic=True,canCrit=True)
    elif kind:row.update(canCrit=True)
    else:row.update(alwaysHits=True,plain=True)
    return row
def bonus(id):
    """What it does for the one it lies on, in the words of Foe.lua."""
    st={}
    for kind,aura,line in effects(id):
        n,what=value(line,'BasePoints'),int(value(line,'Misc'))
        if aura=='A_MOD_ARMOR_NO_MODS' and n>0:st['firm']=tidy(n)
        elif aura=='A_MOD_DODGE_PERCENT':st['dodgep']=tidy(n)
        elif aura=='A_MOD_PARRY_PERCENT':st['parryp']=tidy(n)
        elif aura=='A_MOD_BLOCK_PERCENT':st['blockp']=tidy(n)
        elif aura=='A_MOD_SKILL' and what==95:st['def']=tidy(n)
        elif aura=='A_MOD_DAMAGE_TAKEN' and n<0 and what&1:st['less']=tidy(-n)
        elif aura=='A_MOD_STAT' and what==-1:st.update(str=tidy(n),agi=tidy(n))
        elif aura=='A_MOD_DAMAGE_DONE' and what&2:st['sp']=tidy(n)
    return dict(kind='buff',stats=st,dur=lasts(id)) if st else None
def bubble(id):
    line=next((l for k,a,l in effects(id) if a=='A_SCHOOL_ABSORB'),None)
    if not line:return
    assert int(value(line,'Misc'))&1,('It stops no blow',id)
    row=dict(kind='guard',absorb=tidy(value(line,'BasePoints')),dur=max(0,lasts(id)) or None,spread=tidy(value(line,'Variance')) or None)
    return {k:v for k,v in row.items() if v is not None}
def slow(id):
    line=next((l for k,a,l in effects(id) if a=='A_MOD_MELEE_HASTE_3' and value(l,'BasePoints')<0),None)
    return line and dict(kind='guard',slow=tidy(1-value(line,'BasePoints')/100),dur=lasts(id))
def does(id):return bubble(id) or slow(id) or bonus(id) or hit(id)
def listener(start,then,hears):
    row=dict(spell=then,label=named(then),hears=hears,**does(then));h=head(start)
    if 'RPPM' in h:row['foePpm']=tidy(value(h,'RPPM'))
    else:
        source=re.search(r'ProcChanceEffect: (\d)',h)
        row['chance']=tidy((value(effects(start)[int(source[1])-1][2],'BasePoints') if source else value(h,'ProcChance'))/100)
    if 'ICDMs' in h:row['icd']=tidy(value(h,'ICDMs')/1000)
    return row
def sets(db):
    """The steps that add to a technique of a tank, once every step that he can reach is known to be played, said or worth nothing."""
    steps=json.loads((src/'assets/database/tooltips.json').read_text(encoding='utf8'))['sets']
    for who in FIGHTS:
        worn={i['setId'] for i in db['items'] if i.get('setId') and wears(i,who)}
        blows=tuple(MINE[who].values())+({122:[2],261:[2],2136:[5]},) if who in MINE else (SET_SHARED,{k:v[1] for k,v in SETS.items()},SET_MISSING,SET_VERSUS,{k:[3] for k in SLAYER})
        lists=(SET_PLAYED,SET_UNREAD,SET_IDLE,OTHERS[who],*blows)
        odd=[(k,steps[str(k)]['n'],n,spell) for k in sorted(worn) for n,spell in steps[str(k)]['b'] if given(spell)[1] and not any(n in t.get(k,()) for t in lists)]
        if odd:raise ValueError(('Steps of a set to read for a tank',who,odd))
        twice=[(k,n) for k,v in SET_IDLE.items() for n in v if any(n in t.get(k,()) for t in lists if t is not SET_IDLE)]
        assert not twice,('Played or said, and worth nothing?',who,twice)
    return {k:{n:{word:tidy(value(effects(spell)[0][2],'BasePoints'))} for n,(word,spell) in v.items()} for k,v in SET_PLAYED.items()}
def mine(who,db):
    """What FoePieces.lua adds to the tables above when a tank of this class plays."""
    steps=json.loads((src/'assets/database/tooltips.json').read_text(encoding='utf8'))['sets']
    spells={(int(k),n):[s for m,s in v['b'] if m==n] for k,v in steps.items() for n,_ in v['b']}
    names={i['id']:i['name'] for i in db['items']}
    own,out=MINE[who],{}
    def proc(id,n):
        if id in SETS:return {n:SETS[id][1][n]}
        start,=spells[id,n]
        then=re.search(r'TriggerID: (\d+)',effects(start)[0][2])
        return {n:dict(procs=[listener(start,int(then[1]),'struck')])} if does_guard(int(then[1])) else True
    out['setProcs']={id:proc(id,n) for id,(n,) in own['procs'].items()}
    out['setStats']={id:{n:{word:tidy(value(effects(spells[id,n][0])[0][2],'BasePoints'))} for n,word in v.items()} for id,v in own['stats'].items()}
    out['setVersus']={id:{n:SET_VERSUS[id][n] for n in v} for id,v in own['versus'].items()}
    out['sets']={id:{n:{} for n in v} for id,v in own['read'].items()}
    out['setUnread']={id:sorted(set(v)|set(SET_UNREAD.get(id,()))) for id,v in own['unread'].items()}
    code=''.join(p.read_text(encoding='utf8') for p in (src/'sim'/who.lower()).glob('item_*.go'))
    proper,pieces=PROPER[who],{}
    for id,(start,then) in proper['mana'].items():
        h=head(start)
        pieces[id]=dict(name=names[id],procs=[dict(spell=then,label=named(then),hears='struck',kind='mana',amount=tidy(value(effects(then)[0][2],'BasePoints')),chance=tidy(value(h,'ProcChance')/100),icd=tidy(value(h,'ICDMs')/1000))])
    for id,(word,field) in proper['times'].items():
        pieces[id]=dict(name=names[id],**{word:float(re.search(r'NewItemEffect\(%d,.*?%s \*= ([\d.]+)'%(id,field),code,re.S)[1])})
    out['pieces'],out['unread']=pieces,{id:True for id in sorted(proper['unread'])}
    return out
def does_guard(id):return bonus(id) is not None
def build():
    db=json.loads((src/'assets/database/db.json').read_text(encoding='utf8'))
    code=''.join(p.read_text(encoding='utf8') for p in (src/'sim/common').rglob('*.go') if '_test' not in p.name)
    pieces={}
    for i in sorted(db['items'],key=lambda i:i['id']):
        id,found=i['id'],i.get('itemEffects') or []
        if not found or not any(wears(i,who) for who in TANKS):continue
        if id not in KNOWN:
            odd=[e['buffId'] for e in found if e['buffId'] in SPELLS for k,a,l in effects(e['buffId']) if a in DEFENSIVE or k in DEFENSIVE or a=='A_MOD_ARMOR_NO_MODS' and value(l,'BasePoints')>0]
            if odd:raise ValueError(('A defensive piece to read',id,i['name'],odd))
            continue
        if id in UNREAD or id in IDLE or id in ALONE:continue
        assert re.search(r'\b%d\b'%id,code),('The reference does not play it',id,i['name'])
        procs,row=[],{}
        for hears,table in (('blocked',BLOCKED),('struck',STRUCK)):
            if id in table:
                pairs=table[id] if isinstance(table[id][0],tuple) else [table[id]]
                procs+=[listener(*pair,hears) for pair in pairs]
        if id in HALVED:
            for p in procs:p['chance']=tidy(p['chance']/2)
        if id in WEAPON:
            ppm=next(e['proc']['ppm'] for e in found if e.get('proc',{}).get('ppm'))
            procs.append(dict(spell=WEAPON[id],label=i['name'],hears='weapon',ppm=ppm,**(bubble(WEAPON[id]) or slow(WEAPON[id]) or bonus(WEAPON[id]))))
        for spell in THORNS.get(id,()):procs.append(dict(spell=spell,label=i['name'],hears='struck',chance=1,**hit(spell)))
        if id in THREAT:row['threat']=tidy(value(next(l for k,a,l in effects(THREAT[id]) if a=='A_MOD_THREAT'),'BasePoints'))
        if id in USED:
            e=next(e for e in found if 'onUse' in e);u=e['onUse'];spell=e['buffId']
            use=does(spell) if id!=19948 else dict(stats={k:v for k,v in bonus(24575)['stats'].items()},dur=lasts(24574),stacks=int(value(head(24575),'MaxStack')))
            use.pop('kind',None)
            if 'absorb' in use or 'stacks' in use:use['custom']='guard'
            charges=int(value(head(spell),'ProcCharges'))
            if charges:use.update(custom='guard',charges=charges)
            if id==272437:use['breaks']=dict(spell=1291099,label=named(1291099),**hit(1291099))
            row['onUse']=dict(spell=spell,label=i['name'],cd=u['cooldownMs']/1000,category=u.get('categoryId'),categoryCd=max(0,u.get('categoryCooldownMs',0))/1000,**use)
            row['onUse'].pop('label')
        for p in procs:
            if p['label']==i['name']:p.pop('label') # the engine says the name of the piece then
        if procs:row['procs']=procs
        pieces[id]=dict(name=i['name'],**row)
    enchants={id:dict(procs=[listener(*pair,'blocked' if pair[0]==pair[1] else 'struck')]) for id,pair in ENCHANTS.items()}
    for id,spell in CHILLS.items():
        ppm=re.search(r'\n    \[%d\] = \{[^\n]*\n[^\n]*\bppm = ([\d.]+)'%id,(root/'DeltaSim/Items.lua').read_text(encoding='utf8').split('  enchants = {')[1])
        enchants[id]=dict(procs=[dict(spell=spell,label=named(spell),hears='weapon',ppm=tidy(float(ppm[1])),**slow(spell))])
    for id,n in menace(code).items():enchants[id]=dict(threat=n)
    odd=[(e['effectId'],e['name']) for e in db['enchants'] for s in e.get('applySpellIds',()) if s in SPELLS and e['effectId'] not in enchants and any(a in DEFENSIVE for k,a,l in effects(s))
         and not any((e.get('unitStats') or {}).get('stats') or ()) and not any((e.get('unitStats') or {}).get('pseudoStats') or ())]
    if odd:raise ValueError(('A defensive enchant to read',odd))
    return pieces,enchants,sets(db),{who:mine(who,db) for who in MINE}
def text():
    pieces,enchants,steps,own=build()
    return len(pieces),len(enchants),f'''-- Generated by tools/tank_effects.py from WoWSims Forever (github.com/wowsims/forever, MIT). Do not edit by hand.
-- What pieces do for whoever is struck, over what the other tables say of them: read for a tank alone (Foe.lua).
local F=DeltaSimFoe
if not F then return end
F.pieces={{{','.join(f'\n [{id}]={lua(row)}' for id,row in pieces.items())}
}}
F.enchants={{{','.join(f'\n [{id}]={lua(row)}' for id,row in enchants.items())}
}}
-- What they do for a tank and that no fight counts: it is said.
F.unread={{{','.join(f'[{id}]=true' for id in sorted(UNREAD))}}}
-- Sets: what a number of pieces adds to one of his techniques, then the numbers whose bonus no fight counts.
F.sets={lua(steps)}
F.setUnread={lua(SET_UNREAD)}
-- What a step sets off or adds, for a class whose engine has no table of its own: true when Items.lua holds the effect.
F.setProcs,F.setStats,F.setVersus={{}},{{}},{{}}
-- What one class alone reads.
for word,rows in pairs(({lua(own)})[DeltaSimClasses.active and DeltaSimClasses.active.key] or {{}}) do for id,row in pairs(rows) do F[word][id]=row end end
'''
if __name__=='__main__':
    pieces,enchants,written=text()
    eol.write(root/'DeltaSim/FoePieces.lua',written,crlf=True)
    print(pieces,'pieces',enchants,'enchants',len(written),'bytes')
