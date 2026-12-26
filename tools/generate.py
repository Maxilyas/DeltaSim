"""Convert the pinned WoWSims database and rogue presets into standalone Lua 5.1: consumables, buffs, set bonuses and
effects of the engine. The equipment of the nine classes is written by tools/gear.py."""
from pathlib import Path
import json,re,sys
from eol import write
from gear import enchants,revision,wears
from source_rows import restarts
root=Path(__file__).resolve().parents[1]
src=root/'.ref/forever'
dest=root/'DeltaSim'
spec=src/'ui/specs/rogue/dps'
rev=revision()
def read(p): return json.loads(p.read_text(encoding="utf-8"))
def lua(x):
    if isinstance(x,dict):
        return '{'+','.join((k if isinstance(k,str) and k.isidentifier() else '['+lua(k)+']')+'='+lua(v) for k,v in x.items() if v is not None and v!=False and v!='')+'}'
    if isinstance(x,list):return '{'+','.join(map(lua,x))+'}'
    return json.dumps(x,ensure_ascii=False)
def output(file,lines):
    write(dest/file,'-- Generated from wowsims/forever '+rev+' (MIT), tools/generate.py\n'+'\n'.join(lines)+'\n')
db=read(src/'assets/database/db.json')
talents=dict(re.findall(r"export const TALENTS_(\w+) = .*?talentsString: '([^']+)'", (spec/'presets.ts').read_text(),re.S))
builds=[]
for name,key,gear,flip in [
    ('Mutilate','MUTILATE_ASN','muti',False),('Combat SS','COMBAT_SS','sinister',True),
    ('Backstab','COMBAT_BS','backstab',True),('Death Mark','SUB_NO_SLICE','hemo',True),
    ('Combat Venom','COMBAT_VENOM','sinister',False),('Hemo Seal Fate','HEMO_SF','hemo',False),
    ('Death Mark + SnD','SUB_WITH_SLICE','hemo',True)]:
    for pre in (True,False):
        file=gear+'/'+gear+('_preraid' if pre else '_ar' if gear=='sinister' else '')
        builds.append(dict(Name=name+(' · Pré-raid' if pre else ' · BiS'),Talents=talents[key],File=file,Flip=flip,Slice=key!='SUB_NO_SLICE',Backstab=key=='COMBAT_BS'))
write(root/'tests/builds.json',json.dumps(builds,indent=2)+'\n')
slots=[1,2,3,15,5,9,10,6,7,8,11,12,13,14,16,17,18]
presets=[]
for b in builds:
    items=read(spec/'gear_sets'/(b['File']+'.gear.json'))['items']
    presets.append(dict(name=b['Name'],code=b['Talents'],flip=b['Flip'],backstab=b['Backstab'],noSlice=not b['Slice'],
                        gear=dict(zip(slots,[i.get('id') for i in items])),ench=dict(zip(slots,[i.get('enchant') for i in items]))))
trees=read(src/'ui/sim/talents/trees/rogue.json')
def talentKey(t):return t['fieldName'][0].upper()+t['fieldName'][1:]
req={talentKey(t):next(talentKey(q) for q in tree['talents'] if q['location']==t['prereqLocation']) for tree in trees for t in tree['talents'] if 'prereqLocation' in t}
# A way through the talents for who levels, like those of tools/gear_modules.py for the other classes: the builds above are
# those of a raid. Each talent up to this rank, in this order, 51 points. What one point adds to the damage of a Rogue of
# this level, alone against a creature (docs/VOLEUR-CHASSEUR-PALADIN.md): 3 % for Efficient Strikes, 4 for Aggression, 5 for
# Dual Wield Specialization, about 1 for the others. Riposte comes at level 20, Aggression at 25, both weapons at 30, Flash of
# Steel at 35, Adrenaline Rush at 40: each on the day it opens.
ROADS=[('combatRoad','efficientStrikes=2 coupDeGrace=3 deflection=3 precision=2 riposte=1 precision=3 composure=2 endurance=1 aggression=3 flawlessExecution=1 '
    'weaponExpertise=1 dualWieldSpecialization=2 bladeFlurry=1 weaponExpertise=2 endurance=2 flashOfSteel=5 adrenalineRush=1 malice=5 remorselessAttacks=2 '
    'ruthlessness=3 lethality=2 hackAndSlash=5 vigor=2 improvedSliceAndDice=1')]
def road(name,order):
    known={t['fieldName']:t for tree in trees for t in tree['talents']};ranks={}
    for step in order.split():
        word,n=step.split('=');assert ranks.get(word,0)<int(n)<=known[word]['maxPoints'],(name,step)
        ranks[word]=int(n)
    assert sum(ranks.values())==51,(name,sum(ranks.values()))
    return dict(name='ROGUE.'+name,measured=True,order=' '.join(step[0].upper()+step[1:] for step in order.split()),
        code='-'.join(''.join(str(ranks.get(t['fieldName'],0)) for t in tree['talents']).rstrip('0') for tree in trees).rstrip('-'))
output('Presets.lua',['DeltaSimPresets = {']+[lua(p)+',' for p in presets]+['}','DeltaSimPrereqs = '+lua(req),
    'if DeltaSimClasses then DeltaSimClasses.modules.ROGUE.roads='+lua([road(*r) for r in ROADS])+' end'])

def rogue(i):
    return not i.get('classAllowlist') or 4 in i['classAllowlist']
items=[i for i in db['items'] if wears(i,'ROGUE')]
sets=sorted({i['setId'] for i in items if i.get('setId')})
(src/'setids.json').write_text(json.dumps(sets))


if '--sets-only' in sys.argv:sys.exit(0)
if not (src/'effects.json').exists():
    print('Run TestDeltaSimEffects and repeat');exit()
stat={0:'str',1:'agi',2:'sta',3:'int',5:'sp',7:'fire',10:'nature',12:'pierce',14:'ap',17:'hr',18:'cr',19:'haste',20:'arp',21:'er',29:'hp',37:'phys'}
pseudo={12:'hit',13:'sh',14:'crit',15:'sc',20:'speed',27:'exp'}
def stats(a,p=()):
    def convert(d,keys):
        return {keys[int(k)]:v for k,v in (d.items() if isinstance(d,dict) else enumerate(d)) if v and int(k) in keys}
    return {**convert(a,stat),**convert(p,pseudo)}
def delta(v,base):
    s=stats([x-y for x,y in zip(v['stats'],base['stats'])],[x-y for x,y in zip(v['pseudo_stats'],base['pseudo_stats'])])
    s['hp']=s.get('hp',0)-15*s.get('sta',0)
    s['ap']=s.get('ap',0)-s.get('agi',0)-s.get('str',0)
    s['crit']=s.get('crit',0)-s.get('agi',0)*.0345
    for key,rating,div in [('crit','cr',14),('sc','cr',14),('hit','hr',10),('sh','hr',10),('exp','er',10),('speed','haste',10)]:
        s[key]=s.get(key,0)-s.get(rating,0)/div
    return {k:round(x,6) for k,x in s.items() if abs(x)>1e-6}
ef=read(src/'effects.json')
buffs={k:delta(v,ef['base']) for k,v in ef.items() if not k[0].isdigit() and k!='base'}
for key in ['greaterBlessingOfKings','campFishBowl']:buffs[key]={}
bonuses={}
for sid in sets:
    prev=ef['base']
    for n in range(1,9):
        v=ef.get(f'{sid}_{n}')
        if v:
            add=delta(v,prev)
            if add:bonuses.setdefault(sid,{})[n]=add
            prev=v
catalog=['DeltaSimCatalog = {','consumes = {']
def unit(e):
    data=e['unitStats']
    return stats(data.get('stats',[]),data.get('pseudoStats',[]))
def mobstats(a):
    out={}
    for e in a.get('mobTypeStats',[]):
        for n in e['mobTypes']:
            st=out.setdefault(n,{})
            for k,v in unit(e).items():st[k]=st.get(k,0)+v
    return out or None
consumes=[i for i in db['consumables'] if rogue(i) and i.get('lvl',0)<=60]
spellText=(src/'sim/core/spelldata/spells_auto_gen.go').read_text(encoding="utf-8")
spells={int(k):v for k,v in re.findall(r'^\t\{ID: (\d+), Name: (.*?)(?=^\t\{ID: |\Z)',spellText,re.M|re.S)}
def field(row,key):
    m=re.search(r'\b'+key+r': (-?[\d.]+)',row)
    return float(m[1]) if m else 0
def consumeData(i):
    if not i.get('itemEffects'):return {}
    effect=i['itemEffects'][0]; use=effect.get('onUse',{})
    sp=spells.get(effect.get('buffId'),'')
    data=dict(category=i.get('categoryId'),duration=field(sp,'DurationMs')/1000,
              cd=max(use.get('cooldownMs',0),use.get('categoryCooldownMs',0),field(sp,'CooldownMs'),field(sp,'CategoryCooldownMs'))/1000)
    if i.get('damages'):
        for line in sp.splitlines():
            if 'E_SCHOOL_DAMAGE,' in line:
                data.update(damage=field(line,'BasePoints'),spread=round(field(line,'Variance'),5),cast=field(sp,'CastTimeMs')/1000)
                # A spell whose mechanic is a stun misses a boss whole, its damage included (shared_utils.go, SpellFlagStun).
                if re.search(r'[ {]Mechanic: 12\b',sp.splitlines()[0]):data['stun']=True
                # Without a defense type it always lands, and crits at the class's base chance alone (procDamageSpell).
                if not field(sp.splitlines()[0],'DefenseType'):data['plain']=True
                break
        if restarts(sp.splitlines()[0]):data['restarts']=True
    return data
consumableIcons={q['id']:q.get('icon') for q in db['itemIcons']}
for i in consumes:
    tmp=i.get('temporaryEnchant',{})
    properties=unit(tmp) if 'unitStats' in tmp else unit(i)
    if i['id']==18262:properties={'crit':2}
    catalog.append(f"[{i['id']}]="+lua(dict(name=i['name'],kind=i.get('type',0),icon=consumableIcons.get(i['id']),stats=properties,**consumeData(i),flat=tmp.get('weaponDamage'),group=i.get('groupKey'),effect=tmp.get('effectId'),mask=i.get('weaponSubclassMask'),mobs=mobstats(i),zone=[dict(zoneIds=z['zoneIds'],stats=unit(z)) for z in i.get('zoneStats',[])] or None))+',')
catalog+=['},','buffs = '+lua(buffs)+',','sets = '+lua(bonuses)+',','}']
# Expand the prototype with single-target effects where both the rate and spell damage are available.
# Skip unknown proc rates, ranged-only weapons and target debuffs.
for item in items:
    iid=item['id']
    for effect in item.get('itemEffects',[]):
        sid=effect.get('buffId')
        data=spells.get(sid,'')
        direct=next((x for x in data.splitlines() if 'E_SCHOOL_DAMAGE,' in x),None)
        if not direct:continue
        ppm=effect.get('proc',{}).get('ppm')
        use=effect.get('onUse',{})
        name=item['name']
        damage=field(direct,'BasePoints')
        width=damage*field(direct,'Variance')/2
        if not damage:continue
        if ppm and item['type']==13 and item.get("weaponType")!=5:
            school={2:"Holy",4:"Fire",8:"Nature",16:"Frost",32:"Shadow",64:"Arcane"}.get(field(data,"School"))
            if not school:continue
            rule=dict(name=name,procs=[dict(spell=sid,label=name,hears='weapon',ppm=ppm,icd=effect['proc'].get('icdMs',0)/1000,
                 kind="damage",school=school,magic=True,canCrit=True,min=round(damage-width,3),max=round(damage+width,3))])
        elif use.get('cooldownMs',0)>0:
            dot=next((x for x in data.splitlines() if 'A_PERIODIC_DAMAGE,' in x),'')
            rule=dict(name=name,onUse=dict(custom="damage",damage=damage,width=round(width,3),spell=sid,physical=field(data,"School")==1,
                cd=use['cooldownMs']/1000,category=use.get('categoryId'),categoryCd=max(0,use.get('categoryCooldownMs',0))/1000,
                dot=field(dot,"BasePoints"),period=field(dot,"PeriodMs")/1000,dur=field(data,"DurationMs")/1000,near=0<field(data,"MaxRange")<=10 or None))
        else:continue
        catalog.append(f'DeltaSimItems.items[{iid}] = DeltaSimItems.items[{iid}] or '+lua(rule))
from effect_rules import build
catalog+=build(items,spells,field,lua)
# Match a known item and its individual trigger. Shared spells can have distinct rates. The table also describes the
# two-handed weapons of the other classes: their rates come from the same database.
known=set(map(int,re.findall(r'^    \[(\d+)\] = \{ name = ',(dest/'Items.lua').read_text(encoding='utf-8').replace('\r\n','\n').split('  enchants = {')[0],re.M)))
rates={i["id"]:{e["buffId"]:e["proc"]["ppm"] for e in i.get("itemEffects",[]) if e.get("proc",{}).get("ppm")} for i in db['items'] if i in items or i['id'] in known}
catalog.extend(["do","local rates="+lua({i:t for i,t in rates.items() if t}),
    "for id,spells in pairs(rates) do",
    " for _,proc in ipairs((DeltaSimItems.items[id] or {}).procs or {}) do",
    "  if proc.ppm and spells[proc.spell] then proc.ppm=spells[proc.spell] end",
    " end","end","end"])

# Local fallback texture names for the rogue spellbook and triggered effects.
raw=(dest/'Items.lua').read_text(encoding="utf-8")+'\n'+'\n'.join(catalog)
ids=set(map(int,re.findall(r'\bspell\s*=\s*(\d+)',raw)))
ids.update(map(int,re.findall(r'\d+', (dest/'Data.lua').read_text(encoding='utf-8'))))
ids.update([8512,8227,435467])
ids.update(e['spell'] for who,e in enchants() if 'ROGUE' in who)
catalog.append('DeltaSimSpellIcons = '+lua({x['id']:x.get('icon') for x in db['spellIcons'] if x['id'] in ids}))
output('Catalog.lua',catalog)
print(len(consumes),'consumes',len(buffs),'buffs',len(bonuses),'static sets')


# The rotation is compiled by its own script.
import rotation
rotation.build()

