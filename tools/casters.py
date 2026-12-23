"""What the classes that fight with spells read besides the shared tables: DeltaSim/Casters.lua.

Spells, talents and the effects of pieces come from the spell rows of the pinned WoWSims revision
(sim/core/spelldata/spells_auto_gen.go): a talent reaches a spell when its class mask names it, exactly as the reference
reads it, so no list of "which talent helps which spell" is kept by hand. A new class adds its spells and auras to
CLASSES; the tool finds the modifiers.

What a buff, a set and a consumable add to the statistics is measured by the reference itself:

    RS_EFFECTS=1 ../bin/caster_bench mage        (from .ref/forever, see tools/caster_bench.go)

This script has never been run yet. The Casters.lua of the repository was written by hand in the same layout, and
tests/mage.py compares its numbers with the rows of the reference. Compare the two files before keeping a new one."""
import json,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from eol import write
from gear import numbers,pinned
from source_rows import db
src=root/'.ref/forever'
rev=pinned()
text=(src/'sim/core/spelldata/spells_auto_gen.go').read_text(encoding='utf8')
ROWS={int(p.split(',',1)[0]):p.split('\n\t},')[0] for p in text.split('\n\t{ID: ')[1:]}
CURVES={int(k):json.loads(v.replace('{','[').replace('}',']')) for k,v in
        re.findall(r'\n\t(\d+):\s*(\{\{.*?\}\}),',text.split('var generatedCurves')[1].split('generatedHandTriggers')[0])}
constants=''.join(p.read_text(encoding='utf8') for p in (src/'sim/core/dbcenums').glob('*.go'))
OPS={int(n):k for k,n in re.findall(r'SPELLMOD_(\w+)\s+SpellModOp = (\d+)',constants)}
SCHOOL={1:'physical',2:'holy',4:'fire',8:'nature',16:'frost',32:'shadow',64:'arcane'}
# The order in which the reference looks for the one school that gives a spell its power and its multiplier.
FIRST=[1,64,4,16,2,8,32]
LEVEL=60

# ---- reading rows
def number(row,key,default=0):
    m=re.search(r'\b'+key+r': (-?[\d.]+)',row)
    return float(m[1]) if m else default
def short(x):
    """The files hold 32-bit numbers: 0.8140000104904175 is 0.814."""
    x=float('%.7g'%x)
    return int(x) if x==int(x) else x
def head(row):return row.split('Effects: []Effect{')[0]
def effects(row):return [l for l in row.splitlines() if re.search(r'\bType: dbcenums\.E_',l)]
def kind(e):return re.search(r'Type: dbcenums\.E_(\w+)',e)[1]
def aura(e):
    m=re.search(r'Aura: dbcenums\.A_(\w+)',e)
    return m[1] if m else None
def mask(text):
    """{word: bits} of the class flags."""
    m=re.search(r'ClassFlags\{Family: (\d+)(?:, Mask: \[4\]uint32\{(.*?)\})?',text)
    if not m or not m[2]:return int(m[1]) if m else 0,{}
    return int(m[1]),{int(w):int(b) for w,b in re.findall(r'(\d+): (\d+)',m[2])}
def flag(row,word,bit):
    m=re.search(r'Attr: \[17\]uint32\{(.*?)\}',row)
    words={int(w):int(b,16) for w,b in re.findall(r'(\d+): (0x[0-9a-f]+)',m[1])} if m else {}
    return bool(words.get(word,0)&bit)
def named(row):return re.search(r'Name: "((?:[^"\\]|\\.)*)"',row)[1]
def gain(e):
    top=number(e,'MaxLevel') or LEVEL
    return number(e,'PPL')*max(0,min(LEVEL,top)-number(e,'BaseLevel'))
DAMAGE=('SCHOOL_DAMAGE','HEALTH_LEECH')
def binary(row):
    """Resists all or nothing: a magic spell that does something else beside its damage (spelldata/spell.go, IsBinary)."""
    if number(head(row),'DefenseType')!=1:return False
    damage=beside=False
    for e in effects(row):
        k,a=kind(e),aura(e)
        if k in DAMAGE or k.startswith('APPLY') and a in ('PERIODIC_DAMAGE','PERIODIC_LEECH','PERIODIC_DAMAGE_PERCENT','DAMAGE_SHIELD','PROC_TRIGGER_DAMAGE','PERIODIC_MANA_LEECH'):damage=True
        elif k in ('INTERRUPT_CAST','DUMMY','SCRIPT_EFFECT','ENERGIZE','CREATE_AREATRIGGER'):beside=True
        elif k.startswith('APPLY') and a not in ('DUMMY','PERIODIC_DUMMY') and not re.search(r'Target: \[2\]dbcenums\.ImplicitTarget\{1,',e):beside=True
    return damage and beside
def schools(row):
    bits=int(number(head(row),'School'))
    return [SCHOOL[b] for b in FIRST if bits&b]
def spell(i,**more):
    """One spell as the engine reads it: base points that roll, what the level adds, share of the power, cost, clocks."""
    row=ROWS[i];h=head(row)
    out=dict(id=i,name=named(row),school=schools(row)[0])
    if len(schools(row))>1:out['also']=schools(row)[1]
    for e in effects(row):
        if kind(e) in DAMAGE and 'base' not in out:
            out.update(base=short(number(e,'BasePoints')),gain=short(gain(e)),spread=short(number(e,'Variance')),coef=short(number(e,'SPCoef')))
        if aura(e)=='PERIODIC_DAMAGE':
            period=number(e,'PeriodMs')/1000
            out['dot']=dict(tick=short(number(e,'BasePoints')+gain(e)),coef=short(number(e,'SPCoef')),period=short(period),count=round(number(h,'DurationMs')/1000/period))
    cost=re.search(r'Powers: \[\]Power\{\{(.*?)\}',row)
    if cost:
        out['cost']=short(number(cost[1],'Cost'));out['share']=short(number(cost[1],'CostPct'))
    out.update(cast=short(max(0,number(h,'CastTimeMs'))/1000),gcd=short(number(h,'GCDMs')/1000),cd=short(max(number(h,'CooldownMs'),number(h,'CategoryCooldownMs'))/1000),
        category=short(number(h,'Category')),speed=short(number(h,'Speed')),binary=binary(row),noCrit=flag(row,2,0x20000000))
    if number(h,'DurationMs')>0:out['dur']=short(number(h,'DurationMs')/1000)
    out.update(more)
    return {k:v for k,v in out.items() if v or k=='base'}
def points(i,which=None):
    """The base points of the effects of a row, in their order."""
    values=[short(number(e,'BasePoints')) for e in effects(ROWS[i])]
    return values if which is None else values[which-1]
def one(i,**more):
    """An aura: how long it lasts, how many times it stacks, the points of its effects."""
    h=head(ROWS[i])
    out=dict(id=i,dur=short(number(h,'DurationMs')/1000) if number(h,'DurationMs')>0 else None,stacks=short(max(number(h,'MaxStack'),number(h,'ProcCharges'))),
        chance=short(number(h,'ProcChance')) if 0<number(h,'ProcChance')<100 else None,icd=short(number(h,'ICDMs')/1000),cd=short(max(number(h,'CooldownMs'),number(h,'CategoryCooldownMs'))/1000),
        category=short(number(h,'Category')),e=points(i))
    out.update(more)
    return {k:v for k,v in out.items() if v}

# ---- the classes
# spells: name -> row, or (row, row of what it fires). auras: name -> row. Everything else is found.
CLASSES={
 'MAGE':dict(tree='mage',family=3,
  spells=dict(frostbolt=10181,frostboltBook=25304,iceLance=1240047,coneOfCold=10161,blizzard=10187,blizzardTick=1279949,iceBarrier=13033,
   fireball=10151,fireballBook=25306,pyroblast=18809,scorch=10207,fireBlast=10199,frostfireBolt=1237313,arcaneBlast=1239700,arcaneWrath=1326082,
   arcaneMissiles=10212,missile=10274,arcaneMissilesBook=25345,missileBook=25346,evocation=12051,blink=1953),
  auras=dict(arcaneCharge=400573,missileBarrage=400589,clearcasting=12536,heatingUp=400625,fireVulnerability=22959,ignite=412538,fingersOfFrost=400669,
   wintersChill=12579,frigidPower=1326891,iceBarrier=13033,combustion=11129,combustionCrit=28682,arcanePower=12042,presenceOfMind=12043,coldSnap=12472,
   # Read Leyline (1259705, 1270842) has no row in the generated file: MageCombat.lua holds its numbers, from racials.go.
   mageArmor=22783,evocation=12051,manaflare=1301488,evocationSet=28763,elementalVulnerability=28771,elementalVulnerabilityDebuff=28772,
   enigma=26129,arcanePotency=24544,ruby=10058,citrine=10057,jade=10052,agate=5405)),
}
# The operations of a talent on a spell that the engine knows, and the name of the field that carries them.
WORDS=dict(DAMAGE='direct',DOT='ticks',CRITICAL_CHANCE='crit',CRIT_DAMAGE_BONUS='bonus',CASTING_TIME='cast',COOLDOWN='cd',COST='cost',RESIST_MISS_CHANCE='hit')
def reach(e,spells):
    """The names of the spells that the class mask of an effect reaches."""
    family,bits=mask(e)
    return [n for n,i in spells.items() if (lambda f,b:f==family and any(b.get(w,0)&v for w,v in bits.items()))(*mask(head(ROWS[i])))]
def modifiers(i,spells):
    """{spell: {field: effect number}} of one row, for the effects that change the spells its mask names."""
    out=[]
    for n,e in enumerate(effects(ROWS[i]),1):
        if aura(e) not in ('ADD_PCT_MODIFIER','ADD_FLAT_MODIFIER'):continue
        op=OPS[int(number(e,'Misc'))]
        if op not in WORDS:continue
        for name in reach(e,spells):out.append((name,WORDS[op],n))
    return out
def table(token):
    c=CLASSES[token]
    trees=json.loads((src/('ui/sim/talents/trees/%s.json'%c['tree'])).read_text(encoding='utf8'))
    spells={k:spell(i) for k,i in c['spells'].items()}
    talents={}
    for tree in trees:
        for t in tree['talents']:
            i,key=t['spellId'],t['fieldName']
            if t['maxPoints']==1:
                values=[[v] for v in points(i)]
            else:
                curve=CURVES.get(i,[])
                values=[curve[n] if n<len(curve) else [v]*t['maxPoints'] for n,v in enumerate(points(i))]
            talents[key]=[[short(v) for v in row] for row in values]
            for name,field,n in modifiers(i,c['spells']):
                if t['maxPoints']>1:spells[name].setdefault('talents',{}).setdefault(field,{})[key]=n
    # What an aura does to the spells its mask names: {aura={field={spell=true}}}.
    helped={}
    for key,i in c['auras'].items():
        for name,field,n in modifiers(i,c['spells']):helped.setdefault(key,{}).setdefault(field,{})[name]=points(i,n)
    return dict(spells=spells,talents=talents,auras={k:one(i) for k,i in c['auras'].items()},reach=helped)

# ---- pieces, enchants and set bonuses that a spell triggers or that are used
ITEMS={i['id']:i for i in db['items']}
def effect_of(item,n=0):return ITEMS[item]['itemEffects'][n]
def use(item,**more):
    e=effect_of(item);u=e['onUse'];h=head(ROWS[e['buffId']])
    out=dict(spell=e['buffId'],dur=short(number(h,'DurationMs')/1000),cd=u['cooldownMs']/1000,category=u.get('categoryId'),categoryCd=max(0,u.get('categoryCooldownMs',0))/1000)
    out.update(more)
    return {k:v for k,v in out.items() if v}
STAT={3:'int',4:'spi'}
def given(i):
    """The statistics that the auras of a row give, in the words of Gear.lua."""
    out={}
    def add(k,v):out[k]=short(out.get(k,0)+v)
    for e in effects(ROWS[i]):
        a,v,misc=aura(e),number(e,'BasePoints'),int(number(e,'Misc'))
        if a=='MOD_DAMAGE_DONE':
            if misc&126==126:add('sp',v)
            else:
                for b,k in SCHOOL.items():
                    if misc&b and b>1:add(k,v)
        elif a=='MOD_STAT' and misc in STAT:add(STAT[misc],v)
        elif a=='MOD_SPELL_HIT_CHANCE':add('sh',v)
        elif a in ('MOD_SPELL_CRIT_CHANCE','MOD_CRIT_PCT'):add('sc',v)
        elif a=='MOD_CASTING_SPEED_NOT_STACK':add('cast',v)
        elif a=='MOD_TARGET_RESISTANCE':add('pierce',-v)
        elif a=='MOD_FLAT_SPELL_DAMAGE_VERSUS':out.setdefault('versus',{})[misc]=short(v)
    return out
def energy(i):
    """Least, most, seconds between two gains and their number."""
    for e in effects(ROWS[i]):
        v,w=number(e,'BasePoints')+gain(e),number(e,'Variance')
        if kind(e)=='ENERGIZE':return dict(mana=[short(round(v*(1-w/2))),short(round(v*(1+w/2)))])
        if aura(e)=='PERIODIC_ENERGIZE':
            period=number(e,'PeriodMs')/1000
            return dict(mana=[short(v),short(v)],every=short(period),count=round(number(head(ROWS[i]),'DurationMs')/1000/period))
    return {}
def bolt(i):
    row=ROWS[i];e=next(e for e in effects(row) if kind(e) in DAMAGE)
    v,w=number(e,'BasePoints')+gain(e),number(e,'Variance')
    out=dict(school=schools(row)[0],min=short(round(v-v*w/2,2)),max=short(round(v+v*w/2,2)),speed=short(number(head(row),'Speed')),noCrit=flag(row,2,0x20000000))
    return {k:x for k,x in out.items() if x}
def versus(i):
    """The creatures against which a row hits harder: {kinds or families}, factor."""
    row=ROWS[i]
    n=int(number(row,'VersusEffectIndex')) or 0
    types=re.search(r'VersusMobTypes: \[\]int32\{(.*?)\}',row);families=re.search(r'VersusFamilies: \[\]int32\{(.*?)\}',row)
    if not types and not families:return {}
    factor=short(number([e for e in effects(row) if int(number(e,'Index'))==n][0],'BasePoints'))
    return dict(times=factor,mobs=types and [int(x) for x in types[1].split(',')],families=families and [int(x) for x in families[1].split(',')])
def rate(i):
    h=head(ROWS[i])
    out={}
    if number(h,'RPPM'):out['ppm']=short(number(h,'RPPM'))
    elif number(h,'ProcChance')<100:out['chance']=short(number(h,'ProcChance')/100)
    else:out['chance']=1
    if number(h,'ICDMs'):out['icd']=short(number(h,'ICDMs')/1000)
    return out
def rule(trigger,on,**more):
    """on: "cast" once a cast is over, "hit" each direct spell that lands, "damage" the same when it hurts."""
    return dict(id=trigger,on=on,**rate(trigger),**more)
def grants(i):return dict(kind='buff',spell=i,stats=given(i),dur=short(number(head(ROWS[i]),'DurationMs')/1000))
def fires(i,*more):
    return dict(kind='bolt',spell=i,bolts=[bolt(j) for j in (i,)+more],**({'versus':versus(i)} if versus(i) else {}))
def procs():
    """{item: [rules]}. items_trinkets.go, items_weapons.go and the generated registrations say what each one hears."""
    out={
        19288:[rule(23688,'cast',**grants(23684))],
        21190:[rule(25906,'hit',**grants(25907))],
        22268:[rule(1318931,'hit',**grants(1318930))],
        # One in two of each school. An area channel's landing rolls nothing.
        278304:[rule(1308128,'hit',now=True,area=0,kind='bolt',spell=1308132,bolts=[bolt(1308131),bolt(1308132)],versus=versus(1308128))],
        278229:[rule(1307315,'hit',now=True,**fires(1307288))],
        22458:[rule(1300435,'hit',now=True,**fires(1300437,1300438))],
        11750:[rule(1300781,'hit',now=True,**fires(1300782))],
        5028:[rule(1326019,'hit',**fires(1312330))],
        9419:[rule(1293980,'hit',**fires(18083))],
        18321:[rule(1302190,'hit',kind='mana',spell=1302191,**energy(1302191))],
        # Its bolt takes no share for Spell Piercing (EV-0142) and gives mana as it lands.
        17780:[rule(21978,'hit',plain=True,**fires(27860),**energy(27860))],
        260205:[rule(1318159,'damage',now=True,**fires(1265634))],
    }
    out[260205][0]['versus']=versus(1318159)
    out[260205][0]['bolts'][0].pop('speed',None)
    out[17780][0]['kind']='bolt'
    return out
def uses():
    out={}
    for i in (13968,18820,19339,21473,23046,249469,272439,284042):
        out[i]=use(i,stats=given(effect_of(i)['buffId']))
    # Gone with the first critical strike (ProcCharges 1).
    out[272438]=use(272438,stats=given(1291101),spent='crit')
    for i in (7515,9397,11819,13143,14152,18371,20525,23027):
        gives=energy(effect_of(i)['buffId'])
        assert gives,i
        out[i]=use(i,**gives)
    # One share less for every damage spell cast (items_trinkets.go registerCountdownOnUse), one more for every one landed.
    out[19950]=use(19950,step=17,count=12,falls=True)
    out[22678]=use(22678,step=points(28204,1),count=int(number(head(ROWS[28204]),'MaxStack')))
    out[19959]=use(19959,only='MAGE',key='arcanePotency')
    for i in (13171,11905,21891):
        out[i]=use(i,bolt=bolt(effect_of(i)['buffId']))
    return out
CASTERS={5:'PRIEST',7:'SHAMAN',8:'MAGE',9:'WARLOCK',11:'DRUID'}
def bonuses():
    """{set: {pieces: rule}} of what no statistic holds."""
    mana=lambda i:rule(i,'cast',kind='mana',spell=450554,**energy(450554))
    return {181:{5:mana(450527)},182:{5:mana(450576)},183:{5:mana(450585)},1671:{4:mana(450527)}}
def enchants():
    return {
        7941:rule(1231152,'hit',**grants(1231138),**energy(1231138)),
        7942:rule(1231163,'hit',**grants(1231162),**energy(1231162)),
        # Spirit doubled. One roll for each cast (EV-0229).
        8216:rule(1248758,'hit',once=True,kind='buff',spell=1299796,spirit=points(1299796,1),dur=short(number(head(ROWS[1299796]),'DurationMs')/1000)),
        # The next spells of the class crit. Critical strikes roll nothing (EV-0149). The class says which spells spend it.
        8217:dict(id=1248806,on='damage',once=True,noCrit=True,chance=revelation(),kind='sure',spell=1248806,dur=short(number(head(ROWS[1248808]),'DurationMs')/1000)),
    }
def revelation():
    e=next(e for e in db['enchants'] if e['effectId']==8217)
    return next(x['proc']['procChance'] for x in e['enchantEffects'] if x.get('proc',{}).get('procChance'))

# ---- statistics measured by the reference
STATS="str agi sta int heal sp arcane fire frost holy nature shadow pierce spi ap rap feral hr cr haste arp er def block blockv dodge parry armor bonusarmor hp mana mp5 rarc rfire rfrost rnat rshadow phys anm hp5".split()
WANTED={'int','heal','sp','arcane','fire','frost','holy','nature','shadow','pierce','spi','hr','cr','haste','sta','hp','mana','mp5'}
def delta(v,base):
    s={k:x-y for k,x,y in zip(STATS,v['stats'],base['stats'])}
    p=lambda n:v['pseudo_stats'][n]-base['pseudo_stats'][n]
    # What another number of the same row already gives.
    s['mana']-=15*s['int'];s['hp']-=15*s['sta']
    s={k:x for k,x in s.items() if k in WANTED}
    s['sh']=p(13)-s['hr']/10
    s['sc']=p(15)-s['cr']/14-.0168*s['int']
    s['cast']=100*(v['pseudo_stats'][19]/base['pseudo_stats'][19]-1)
    return {k:short(round(x,4)) for k,x in s.items() if abs(x)>1e-6}
def measured():
    path=src/'effects_mage.json'
    if not path.exists():sys.exit('Run caster_bench with RS_EFFECTS=1 in .ref/forever and repeat')
    raw=json.loads(path.read_text(encoding='utf8'));base=raw['base']
    buffs,sets={},{}
    for key,v in raw.items():
        words=key.split()
        if words[0]=='buff' and words[2]=='1':buffs[words[1]]=delta(v,base)
        if words[0]=='set':sets.setdefault(int(words[1]),{})[int(words[2])]=delta(v,base)
    # Only the sets a caster can wear, each step without the one before.
    can={i['setId'] for i in db['items'] if i.get('setId') and i.get('armorType',0)<=3 and (not i.get('classAllowlist') or set(i['classAllowlist'])&set(CASTERS))}
    steps={}
    for k,rows in sets.items():
        if k not in can:continue
        prev={}
        for n in sorted(rows):
            now=rows[n];more={s:short(round(now.get(s,0)-prev.get(s,0),4)) for s in set(now)|set(prev)}
            more={s:x for s,x in more.items() if x}
            if more:steps.setdefault(k,{})[n]=more
            prev=now
    return {k:v for k,v in buffs.items() if v},steps
KEEP=WANTED|{'sh','sc','cast'}
SHARED={'str','agi','sta','int','sp','fire','nature','pierce','ap','hr','cr','haste','arp','er','hp','phys','hit','sh','crit','sc','speed','exp'}
icons={q['id']:q.get('icon') for q in db['itemIcons']}
def consumes():
    """What a drink, a stone or a scroll gives a caster when Catalog.lua, written for the Rogue, does not say it all."""
    out={}
    for i in db['consumables']:
        if i.get('lvl',0)>60:continue
        who=[CASTERS[c] for c in i.get('classAllowlist',[]) if c in CASTERS]
        if i.get('classAllowlist') and not who:continue
        tmp=i.get('temporaryEnchant',{});u=(tmp if 'unitStats' in tmp else i).get('unitStats',{})
        stats={k:short(v) for k,v in numbers(u.get('stats',[]),u.get('pseudoStats',[])).items() if k in KEEP}
        row={}
        if i.get('classAllowlist') and 4 not in i['classAllowlist']:
            if not stats:continue
            row=dict(name=i['name'],kind=i.get('type',0),icon=icons.get(i['id']),only=who,mask=i.get('weaponSubclassMask'),group='Imbue' if i.get('weaponSubclassMask') else i.get('groupKey'),effect=tmp.get('effectId'),
                apart=True if i.get('stacksWithElixirs') else None)
        elif not set(stats)-SHARED:continue
        out[i['id']]=dict(row,stats=stats)
    return out
def mana_drinks():
    """Mana potions, and the runes that share their cooldown with the gems of the Mage: least, most, category, cooldown."""
    out={}
    for i in db['consumables']:
        if i.get('type') not in (1,12) or not i.get('itemEffects') or i.get('classAllowlist'):continue
        e=i['itemEffects'][0];g=energy(e['buffId']) if e['buffId'] in ROWS else {}
        mana=[x for x in effects(ROWS.get(e['buffId'],'')) if kind(x)=='ENERGIZE' and not number(x,'Misc')]
        if g and mana and 'every' not in g:
            u=e.get('onUse',{});out[i['id']]=dict(low=g['mana'][0],high=g['mana'][1],category=u.get('categoryId'),cd=max(u.get('categoryCooldownMs',0),u.get('cooldownMs',0))/1000)
    return out

# ---- Lua
def lua(x):
    if isinstance(x,dict):return '{'+','.join((k if isinstance(k,str) and re.fullmatch(r'[A-Za-z_]\w*',k) else '[%s]'%json.dumps(k))+'='+lua(v) for k,v in x.items() if v is not None and v is not False)+'}'
    if isinstance(x,(list,tuple)):return '{'+','.join(map(lua,x))+'}'
    if isinstance(x,bool):return 'true' if x else 'false'
    if isinstance(x,float) and x==int(x):x=int(x)
    return json.dumps(x,ensure_ascii=False)
def build():
    buffs,sets=measured()
    lines=['-- Generated from wowsims/forever '+rev+' (MIT), tools/casters.py',
        '-- What the classes that fight with spells read besides the shared tables: CasterProfiles.lua and CasterEngine.lua.',
        'local class=DeltaSimClasses and DeltaSimClasses.active','if not class or class.engine~="caster" then return end',
        'local S={classes={}}','DeltaSimCasters=S']
    def rows(name,data):
        lines.append(name+'={')
        lines.extend('['+json.dumps(k)+']='+lua(v)+',' if not isinstance(k,str) else k+'='+lua(v)+',' for k,v in sorted(data.items(),key=lambda x:x[0]))
        lines.append('}')
    lines.append('-- What a buff of the group gives, measured on a bare character.');rows('S.buffs',buffs)
    lines.append('-- Sets: what each step adds to the one before, then what a spell triggers.');rows('S.sets',sets);rows('S.bonuses',bonuses())
    lines.append('-- Drinks, stones and scrolls whose row in Catalog.lua lacks something, and what restores mana.');rows('S.consumes',consumes());rows('S.mana',mana_drinks())
    lines.append('-- Pieces and enchants: rules heard by the spells, then pieces to use.');rows('S.procs',procs());rows('S.uses',uses());rows('S.enchants',enchants())
    for token in CLASSES:
        t=table(token)
        lines+=['if class.key=="%s" then'%token,'local C={}','S.class=C','-- talents={field={talent=effect}}: the effect of that talent, at its rank, changes this field of the spell.']
        rows('C.spells',t['spells'])
        lines.append('-- Effects of each talent, rank by rank.');rows('C.talents',t['talents'])
        lines.append('-- Auras: seconds, stacks, points of each effect; then the spells they reach.');rows('C.auras',t['auras']);rows('C.reach',t['reach'])
        lines.append('end')
    write(root/'DeltaSim/Casters.lua','\n'.join(lines)+'\n',crlf=False)
    print('Casters.lua',len(buffs),'buffs',len(sets),'sets',len(consumes()),'consumables',', '.join(k.lower() for k in CLASSES))
if __name__=='__main__':build()
