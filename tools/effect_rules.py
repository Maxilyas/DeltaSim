"""Translate resolved WoWSims spell rows. Keep missing trigger rates unset."""
import re
def build(items,spells,field,lua):
    out=[]
    byid={i['id']:i for i in items}
    info={'out':{},'rate':{},'tips':{}}
    def add(i,rule,tip):
        assert i in byid
        info['tips'][i]=tip
        row=dict(name=byid[i]['name'],**rule)
        out.append(f'RogueSimItems.items[{i}]='+lua(row))
    def make_use(i,**kw):
        e=byid[i]['itemEffects'][0];u=e['onUse']
        return dict(spell=e['buffId'],dur=e.get('effectDurationMs',0)/1000,cd=u['cooldownMs']/1000,category=u.get('categoryId'),categoryCd=max(0,u.get('categoryCooldownMs',0))/1000)|kw
    melee=dict(mhWhite=True,ohWhite=True,mhSpecial=True,ohSpecial=True)
    school={1:"Physical",2:"Holy",4:"Fire",8:"Nature",16:"Frost",32:"Shadow",36:"Shadowflame",64:"Arcane"}
    # Only weapon-bound spells roll on their wielder's individual hand.
    manual={1728,5426,5616,9386,9511,11603,17002,18671,273003,274952,278665,280573,282700,284667,276786,9419,274647,278990}
    for i in sorted(manual|{1265,2942,4446,6472,6681,6904,8225,9453,12621,13032,13361,5197}):
        row=byid[i];e=row['itemEffects'][0];sid=e['buffId'];data=spells[sid]
        proc=e['proc']
        ppm=proc.get('ppm')
        source='weapon'
        if i in (9419,274647,278990):source='spell'
        if i==280573:source=melee
        rule=dict(spell=sid,label=row['name'],kind='damage',hears=source,ppm=ppm,icd=proc.get('icdMs',0)/1000)
        if not ppm:
            info['rate'][i]=True
            rule.update(rateKey=i)
        if i in (280573,278990):rule['mob']=2
        if i==276786:
            rule.update(kind='buff',stats=dict(ap=60),dur=10,versusDemon=True)
            tip='+60 PA pendant 10 s, bonus doublé contre les démons'
        elif i==5197:
            rule.update(kind='buff',stats=dict(phys=1),dur=60)
            tip='+1 dégât physique par coup pendant 60 s'
        else:
            sch=school[field(data,'School')]
            rule.update(school=sch,magic=sch!='Physical',canCrit=True)
            tip=[]
            for line in data.splitlines():
                base=field(line,'BasePoints')
                if 'E_SCHOOL_DAMAGE,' in line:
                    width=field(line,'Variance')*base/2
                    rule.update(min=round(base-width,3),max=round(base+width,3))
                    tip.append(f'{base:g} dégâts')
                if 'A_PERIODIC_DAMAGE,' in line or 'A_PERIODIC_LEECH,' in line:
                    p=field(line,'PeriodMs')/1000;duration=field(data,'DurationMs')/1000
                    assert p and duration
                    rule.update(dot=dict(tick=base,period=p,dur=duration))
                    tip.append(f'{base:g} dégâts toutes les {p:g} s pendant {duration:g} s')
            assert tip
            tip=' + '.join(tip)
            if i in (280573,278990):tip+=' contre les démons'
        if ppm:tip+=f' · {ppm:g} déclenchements/min'
        add(i,dict(procs=[rule]),tip)
    for i,st,tip in [
        (13968,{'spellHit':7},'+7 % toucher des sorts pendant 20 s'),
        (280071,{'agi':33},'+33 Agi pendant 30 s, bonus doublé contre les élémentaires'),
        (18820,{'sp':175},'+175 puissance des sorts'),
        (21473,{'sp':50},'+50 puissance des sorts · résistances partielles exclues'),
        (23046,{'sp':130},'+130 puissance des sorts'),
        (249469,{'oilPower':29},'+29 dégâts de givre et d’ombre')]:
        add(i,dict(onUse=make_use(i,stats=st,elemental=i==280071)),tip)
    # WoWSims items_trinkets.go: 12766 creates the area, 1300240 rolls spell hit per pulse.
    # The final boundary is excluded. A rogue's base spell crit is zero for this effect.
    cloud=make_use(10455)
    aura=spells[1300240]
    tick=next(line for line in aura.splitlines() if 'A_PERIODIC_DAMAGE,' in line)
    bonus=next(line for line in aura.splitlines() if ' Index: 1,' in line)
    period=field(tick,'PeriodMs')/1000
    damage=field(tick,'BasePoints')
    multiplier=field(bonus,'BasePoints')
    assert cloud['spell']==12766 and '1300240' in spells[12766] and field(aura,'School')==8
    assert byid[10455]['creatureFamilies']==[9] and period>0 and damage>0 and multiplier>1
    ticks=int(cloud['dur']/period)-1
    label=f'{ticks} × {damage:g} Nature · toutes les {period:g} s · ×{multiplier:g} contre les Trolls'
    cloud.update(custom='eranikus',period=period,ticks=ticks,damage=damage,
                 family=9,multiplier=multiplier,label=label)
    add(10455,dict(onUse=cloud),label)
    for i,n,base,per in [(744,5,75,1),(14134,3,25,5),(219345,6,84,2)]:
        add(i,dict(onUse=make_use(i,custom='periodic',period=per,ticks=n,damage=base)),f'{n} × {base} dégâts de feu')
    for i,sid in [(10725,13166),(13353,17490),(17067,17490),(13382,6251),(16022,19804)]:
        dur=field(spells[sid],'DurationMs')/1000
        add(i,dict(onUse=make_use(i,custom='guardian',summon=sid,dur=dur)),f'Gardien temporaire · {dur:g} s (estimation)')
    add(10847,dict(procs=[dict(kind='whelp',hears='weapon',ppm=4.5,icd=45,spell=13049)]),'Dragonnet · 15 s, recharge 45 s (estimation)')
    add(278264,{},'+2 % toucher de la main gauche')
    add(278501,{},'+6 % critique sous 25 % de vie de la cible')
    add(867,{},'15 % par coup · 112 dégâts sacrés, triplés contre les morts-vivants · 20 s')
    add(22268,{},'8 % sur poison · +35 puissance des sorts, doublée contre les draconiens')
    add(21190,{},'5 % sur poison · +132 puissance des sorts')
    for i,ppm,damage,spread,both,icd in [(260205,2.95,75,6,True,0),(269741,1.6,105,21,True,0),(278304,2.8,154,31,False,.1),(17780,1.8,112,0,False,.1),(5028,2,56,0,False,0)]:
        rule=dict(hears='both' if both else 'spell',kind='damage',ppm=ppm,icd=icd,magic=True,canCrit=True,min=damage-spread,max=damage+spread,spell=byid[i]['itemEffects'][0]['buffId'])
        add(i,dict(procs=[rule]),f'{damage} dégâts · {ppm:g} déclenchements/min')
    # Only classes of effects with no offensive component under the modeled conditions.
    reasons={
      'Déplacement ou exploration': 'MOD_INCREASE_SPEED MOD_INCREASE_SWIM_SPEED MOD_SPEED_ALWAYS MOD_MOUNTED_SPEED_ALWAYS MOD_MOUNTED_SPEED_NOT_STACK SAFE_FALL MOD_WATER_BREATHING FEATHER_FALL UNTRACKABLE MOD_NO_AMMO MOD_STEALTH MOD_STEALTH_LEVEL MOD_DETECTED_RANGE MOD_INVISIBILITY_DETECT MOD_STEALTH_DETECT TELEPORT_UNITS TRANSFORM CREATE_ITEM ACTIVATE_OBJECT CREATE_LOOT',
      'Protection ou soin':'SCHOOL_ABSORB DAMAGE_SHIELD HEAL PERIODIC_HEAL MOD_RESISTANCE MOD_MECHANIC_RESISTANCE MECHANIC_IMMUNITY MOD_DODGE_PERCENT MOD_ARMOR_NO_MODS MOD_PARRY_PERCENT REFLECT_SPELLS_SCHOOL MOD_BLOCK_PERCENT MOD_BLOCK_VALUE_FLAT MOD_HEALING_DONE MOD_HEALING MOD_HEALTH_REGEN_IN_COMBAT MOD_INCREASE_HEALTH_2 MOD_REGEN MOD_DAMAGE_PERCENT_TAKEN MOD_AURA_DURATION_BY_DISPEL MECHANIC_DURATION_MOD MOD_RANGED_DAMAGE_TAKEN',
      'Contrôle ou menace':'MOD_STUN MOD_CHARM MOD_FEAR MOD_SILENCE MOD_DISARM MOD_DECREASE_SPEED MOD_THREAT THREAT MOD_TOTAL_THREAT DISPEL DISPEL_MECHANIC MOD_MELEE_RANGED_HASTE_2',
      'Mana ou incantation':'MOD_CASTING_SPEED_NOT_STACK MOD_POWER_COST_SCHOOL MOD_POWER_REGEN PERIODIC_ENERGIZE ENERGIZE MOD_MANA_REGEN_INTERRUPT',
    }
    kinds={k:reason for reason,group in reasons.items() for k in group.split()}
    explicit={
     'Soins, protection ou riposte sans coup reçu':[942,11810,17774,18537,19290,19948,21625,21685,249473,278456,278551,284262,15138,13544],
     'Effet utilitaire hors rotation':[5192,18463,19617,273824,280209,260819,260821,260824,10726,10588,4130,11702,208424,285066,277559],
     'Mana ou esprit':[19288,272439,284042,18371,18637],
     'Réduit les dégâts de la cible':[934,1727,6331,14145,275630],
    }
    for i in items:
        id=i['id']
        if id in info['tips'] or not i.get('itemEffects'):continue
        effects=[e['buffId'] for e in i['itemEffects']]
        if id in {16392,16446,16558,22856,23285,272523,272608,272704,272755}:info['out'][id]='Durée de Sprint'
        elif i['type']==14 and all('proc' in e and e['proc'].get('ppm') for e in i['itemEffects']):info['out'][id]='Attaques à distance uniquement'
        elif all(n in spells for n in effects):
            keys=[t for n in effects for t in re.findall(r'(?:Aura|Type): dbcenums.[AE]_(\w+)',spells[n]) if t!='APPLY_AURA']
            if keys and all(k in kinds for k in keys) and not any('ENERGIZE' in spells[n] and 'Misc: 3,' in spells[n] for n in effects):
                info['out'][id]=kinds[keys[0]]
    for reason,ids in explicit.items():
        for id in ids:info['out'][id]=reason
    info['enchOut']={44:'Absorption',63:'Absorption',8220:'Absorption',7223:'Riposte uniquement en cas de coup reçu',1899:'Réduit les dégâts de la cible',8216:'Bonus d’esprit',8217:'Aucune variante pour le Voleur',8721:'Soin après esquive ou parade',8726:'Liaison d’esprits, sans bonus offensif direct'}
    info['enchTips']={7940:'+120 Force pendant 20 s · fréquence à renseigner',7942:'7 % sur poison · +70 puissance des sorts pendant 20 s',7210:'Dégâts de Nature contre les mécaniques · déclenchement partiel'}
    out.append('RogueSimEffectInfo='+lua(info))
    return out
