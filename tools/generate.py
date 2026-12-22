"""Convert the pinned WoWSims database and rogue presets into standalone Lua 5.1."""
from pathlib import Path
import json,re,subprocess,sys
import areas
from eol import write
root=Path(__file__).resolve().parents[1]
src=root/'.ref/forever'
dest=root/'DeltaSim'
spec=src/'ui/specs/rogue/dps'
rev=subprocess.check_output(['git','-C',str(src),'rev-parse','HEAD'],text=True).strip()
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
output('Presets.lua',['DeltaSimPresets = {']+[lua(p)+',' for p in presets]+['}','DeltaSimPrereqs = '+lua(req)])

def rogue(i):
    return not i.get('classAllowlist') or 4 in i['classAllowlist']
def fits(i):
    if not rogue(i) or not i.get('type') or i.get('reqLvl',0)>60 or i.get('armorType',0)>2:return False
    if i['type']==13:return i.get('weaponType') in (1,2,3,4,5,9) and i.get('handType') in (1,2,3)
    if i['type']==14:return i.get('rangedWeaponType') in (1,2,3,4)
    return True
items=[i for i in db['items'] if fits(i)]
setNames={i['setId']:i['setName'] for i in items if i.get('setId')}
sets=sorted(setNames)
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
catalog=['DeltaSimCatalog = {','items = {']
weapons={1:'Axe',2:'Dagger',3:'Fist',4:'Mace',5:'OffHand',9:'Sword'}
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
for i in items:
    a=i['scalingOptions']['0']
    row=dict(name=i['name'],kind=i['type'],ilvl=a.get('ilvl'),q=i['quality'],phase=i['phase'],icon=i.get('icon'),stats=stats(a.get('stats',{}),i.get('pseudoStats',[])),
        wt=weapons.get(i.get('weaponType')),hand=i.get('handType'),ranged=i.get('rangedWeaponType'),speed=i.get('weaponSpeed'),
        low=a.get('weaponDamageMin'),high=a.get('weaponDamageMax'),set=i.get('setId'),unique=i.get('unique'),limit=i.get('limitCategory'),quantity=i.get('limitQuantity'),
        faction=i.get('factionRestriction'),effects=any('Stealth' not in e.get('buffName','') for e in i.get('itemEffects',[])),skills={s['skill']:s['value'] for s in a.get('weaponSkills',[])} or None,
        suffix=i.get('randomSuffixOptions'),points=a.get('randPropPoints') if i.get('randomSuffixOptions') else None,mobs=mobstats(a),areas=areas.stats(a))
    reduced=a.get('reducedCasterWeaponDamage')
    if reduced:row['reduced']=reduced
    catalog.append(f"[{i['id']}]="+lua(row)+',')
catalog+=['},','enchants = {']
enchants=[i for i in db['enchants'] if rogue(i) and 'Enchant 2H Weapon' not in i['name'] and i.get('enchantType',0) not in [1,2,4]]
for i in enchants:
    catalog.append(lua(dict(id=i['effectId'],name=i['name'],types=[i['type']]+i.get('extraTypes',[]),stats=unit(i),apply=i['applySpellIds'][0],product=i.get('itemId') if not i['name'].startswith('Enchant ') else None,phase=i['phase'],
        flat=i.get('weaponDamage'),off=i.get('enchantType')==5,proc=i.get('procKind'),icon=i.get('icon'),spell=i['spellId']))+',')
catalog+=['},','suffixes = {']
for i in db['randomSuffixes']:
    catalog.append(f"[{i['id']}]="+lua(dict(name=i['name'],stats=stats(i['unitStats']['stats']),extra=stats([],i['unitStats'].get('pseudoStats',[])),caster=i.get('reducedCasterDps')))+',')
catalog+=['},','consumes = {']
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
                break
    return data
consumableIcons={q['id']:q.get('icon') for q in db['itemIcons']}
for i in consumes:
    tmp=i.get('temporaryEnchant',{})
    properties=unit(tmp) if 'unitStats' in tmp else unit(i)
    if i['id']==18262:properties={'crit':2}
    catalog.append(f"[{i['id']}]="+lua(dict(name=i['name'],kind=i.get('type',0),icon=consumableIcons.get(i['id']),stats=properties,**consumeData(i),flat=tmp.get('weaponDamage'),group=i.get('groupKey'),effect=tmp.get('effectId'),mask=i.get('weaponSubclassMask'),mobs=mobstats(i),zone=[dict(zoneIds=z['zoneIds'],stats=unit(z)) for z in i.get('zoneStats',[])] or None))+',')
catalog+=['},','buffs = '+lua(buffs)+',','sets = '+lua(bonuses)+',','setNames = '+lua({sid:setNames[sid] for sid in sets})+',','}']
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
            rule=dict(name=name,onUse=dict(custom="damage",damage=damage,width=round(width,3),spell=sid,
                cd=use['cooldownMs']/1000,category=use.get('categoryId'),categoryCd=max(0,use.get('categoryCooldownMs',0))/1000,
                dot=field(dot,"BasePoints"),period=field(dot,"PeriodMs")/1000,dur=field(data,"DurationMs")/1000))
        else:continue
        catalog.append(f'DeltaSimItems.items[{iid}] = DeltaSimItems.items[{iid}] or '+lua(rule))
from effect_rules import build
catalog+=build(items,spells,field,lua)
# Match a known item and its individual trigger. Shared spells can have distinct rates.
rates={i["id"]:{e["buffId"]:e["proc"]["ppm"] for e in i.get("itemEffects",[]) if e.get("proc",{}).get("ppm")} for i in items}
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
catalog.append('DeltaSimSpellIcons = '+lua({x['id']:x.get('icon') for x in db['spellIcons'] if x['id'] in ids}))
output('Catalog.lua',catalog)
print(len(items),'items',len(enchants),'enchants',len(consumes),'consumes',len(buffs),'buffs',len(bonuses),'static sets')


# Compile the APL to ordinary Lua expressions. No loadstring or interpretation of user code.
apl=read(spec/'apls/default.apl.json')
var={v['name']:'v'+str(i) for i,v in enumerate(apl['valueVariables'])}
opts=['useSnD','backstab','stealth','ambush','expose','useVanishGarrote','ambushGhost','ambushVanish','prioSlice']
talent={t['spellId']:talentKey(t) for tree in trees for t in tree['talents']}
ready={13877:'bf',13750:'ar',20572:'bloodFury',1259799:'elune',1259812:'eureka',1329549:'shank',14177:'cb',14183:'premed',14278:'ghost'}
aura={6774:'snd',13877:'bf',1325758:'mark',11198:'expose',11290:'garrote',11275:'rupture',16511:'hemo',1329326:'ghost',13750:'ar',1259799:'elune',1259812:'eureka'}
def expr(x):
    k,v=next(iter(x.items()))
    if k=='const':
        s=v['val']
        return str(float(s[:-1])*60) if s.endswith('m') else s.removesuffix('s')
    if k=='variableRef':return var[v['name']]
    if k in ('and','or'):return '('+(' '+k+' ').join(map(expr,v['vals']))+')'
    if k=='not':return '(not '+expr(v['val'])+')'
    if k in ('cmp','math'):
        op=dict(OpGe='>=',OpLe='<=',OpLt='<',OpGt='>',OpEq='==',OpAdd='+')[v['op']]
        return '('+expr(v['lhs'])+' '+op+' '+expr(v['rhs'])+')'
    if k=='talentIsKnown':
        t=v['talentId']
        return '(T.'+talent[t['spellId']]+' ~= nil)' if not t.get('rank') else '((T.'+talent[t['spellId']]+' or 0) >= '+str(t['rank'])+')'
    if k in ('dotIsActive','dotRemainingTime','auraIsActive','auraRemainingTime'):
        id=v.get('auraId',v.get('spellId'))['spellId']
        if id==14177:return 's.coldBlood'
        key='s.'+aura[id]+'Until'
        return '(t < '+key+')' if k.endswith('Active') else 'max(0,'+key+'-t)'
    if k.startswith('spell'):
        id=v['spellId']['spellId']
        if k=='spellIsKnown':return 'c.known['+str(id)+']'
        if k=='spellCurrentCost':return 's:price('+str(id)+')'
        if k=='spellFullCooldown':return {1259812:'120'}[id]
        timestamp='s.'+ready[id]+'Ready'
        if k=='spellIsReady':return '(c.known['+str(id)+'] and t >= '+timestamp+')'
        if k=='spellTimeToReady':return 'max(0,'+timestamp+'-t)'
    return dict(frontOfTarget='false',currentComboPoints='cp',currentEnergy='en',remainingTime='(s.duration-t)',currentTime='t')[k]
def action(a):
    condition=expr(a['condition']) if 'condition' in a else 'true'
    if 'castSpell' in a:
        spell=a['castSpell']['spellId']
        id=spell.get('spellId',spell.get('itemId',-1))
        # Optional player overrides keep the WoWSims rules when unset.
        if id==11300:
            clause='((cp >= 5) or ((cp >= 4) and v1) or ((cp >= 3) and (c.known[1241584] or v15)) or s.coldBlood)'
            assert clause in condition
            condition=condition.replace(clause,'((not c.evisCP and '+clause+') or (c.evisCP and (cp >= c.evisCP or s.coldBlood or (v15 and cp >= 3))))')
            condition=condition.replace('(not (T.SerratedBlades ~= nil))','(c.ruptureMode==2 or not (T.SerratedBlades ~= nil))')
        if id==11275:
            condition='((not c.ruptureMode and '+condition+') or (c.ruptureMode==1 and cp>=4 and t>=s.ruptureUntil and not v15 and not v18))'
        cmd='s:cast('+str(id)+')'
    elif 'groupReference' in a:
        g=next(g for g in apl['groups'] if g['name']==a['groupReference']['groupName'])
        return 'if '+condition+' then '+action(g['actions'][0]['action'])+' end'
    elif 'strictSequence' in a:
        seq=a['strictSequence']['actions']
        if 'waitUntil' in seq[0]:return 'if '+condition+' and not '+expr(seq[0]['waitUntil']['condition'])+' then return false end'
        cmd='s:sequence('+','.join(str(q['castSpell']['spellId']['spellId']) for q in seq)+')'
        # WoWSims drops the unavailable racial and its readiness test from APL step 13.
        # The remaining step still activates Adrenaline Rush under Slice and Dice.
        if cmd=='s:sequence(1259799,13750)':
            return 'if (not c.known[1259799]) and t<s.sndUntil and s:cast(13750) then return true end\n if '+condition+' and '+cmd+' then return true end'
    elif 'autocastOtherCooldowns' in a:cmd='s:autoCooldowns()'
    else:raise ValueError(a)
    return 'if '+condition+' and '+cmd+' then return true end'
lines=['local max = math.max','function DeltaSimAPL(s)',' local c,t,en,cp = s.c,s.t,s.energy,s.cp',' local T = c.talents']
for i,v in enumerate(apl['valueVariables']):
    val='c.'+opts[i] if i<len(opts) else expr(v['value'])
    lines.append(' local v%d = %s -- %s'%(i,val,v['name']))
lines+=[' '+action(p['action']) for p in apl['priorityList']]
output('Rotation.lua',lines+[' return false','end'])

