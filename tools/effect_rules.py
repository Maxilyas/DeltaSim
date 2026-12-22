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
        out.append(f'DeltaSimItems.items[{i}]='+lua(row))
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
        # Two spell listeners store their PPM on the *trigger*, not the fired spell.
        if i in (9419,274647):
            trigger={9419:1293980,274647:1294644}[i]
            assert str(trigger) in e['buffName'] and str(sid) in spells[trigger]
            ppm=field(spells[trigger],'RPPM')
            assert ppm>0 and 'ProcChancePPM' in spells[trigger]
        source='weapon'
        if i in (9419,274647,278990):source='spell'
        if i==280573:source=melee
        rule=dict(spell=sid,label=row['name'],kind='damage',hears=source,ppm=ppm,icd=proc.get('icdMs',0)/1000)
        if not ppm:
            info['rate'][i]=True
            rule.update(rateKey=i)
        if i in (9419,274647):rule['harmfulCast']=True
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
    # C3. Use the actual damage row, including when the tooltip points to another item.
    def points(spell,kind='E_SCHOOL_DAMAGE'):
        return field(next(line for line in spells[spell].splitlines() if kind+',' in line),'BasePoints')
    def hit(i,sid,hears,tip,**opts):
        v=points(sid)
        assert v>0
        rule=dict(spell=sid,label=byid[i]['name'],kind='damage',hears=hears,magic=True,
                  school=school[field(spells[sid],'School')],min=v,max=v,chance=1,canCrit=True)
        rule.update(opts)
        add(i,dict(procs=[rule]),tip)
    hit(273840,1292675,melee,'2 Ombre par impact · ×4 contre les Murlocs',
        family=14,multiplier=points(1292674,'E_APPLY_AURA'))
    hit(10760,1293782,melee,'4 Nature par impact contre les porcins',onlyFamily=7)
    hit(274159,1293333,melee,'2 Nature par frappe sur la cible · retour sur soi exclu',meleeOnly=True)
    hit(7682,1293429,'weapon','Feu par frappe · +1 par cumul, 10 cumuls pendant 10 s',
        torture=True,canCrit=False,stacks=field(spells[1293451],'MaxStack'),dur=field(spells[1293451],'DurationMs')/1000)
    eye=spells[1311505]
    hit(280032,1315996,'both','15 % par impact · 3 s · 75 % sur la cible · ×3 sur dinosaure',
        chance=field(eye,'ProcChance')/100,icd=field(eye,'ICDMs')/1000,enemyChance=.75,family=17,
        multiplier=field(next(l for l in eye.splitlines() if ' Index: 1,' in l),'BasePoints'))
    bot=make_use(274760,custom='delivery',damage=points(1295633),travel=field(spells[1295633],'MinDuration'))
    bounds=[field(l,'BasePoints') for l in spells[1295271].splitlines() if 'E_DUMMY,' in l]
    assert bounds==[6,8] and bot['dur']==20
    bot.update(low=bounds[0],high=bounds[1])
    add(274760,dict(onUse=bot),'467 Feu après 6 à 8 impacts en 20 s · moitié en zone enneigée')
    for i,custom,step,limit,tip in [
        (19950,'unstable',17,12,'+204 dégâts des sorts · −17 par sort lancé, 20 s'),
        (22678,'ascend',40,5,'+40 dégâts des sorts par cumul · 5 cumuls, 20 s')]:
        add(i,dict(onUse=make_use(i,custom=custom,step=step,limit=limit)),tip)
    # Creature templates absent from GuardianCreatures. Allow measured totals only.
    info['observed']={}
    for i in [3456,14022,14023,21326,21579,228162,268873,274761,276744]:
        use=make_use(i,custom='observed',observed=i)
        sid=1295661 if i==274761 else use['spell']
        assert 'E_SUMMON,' in spells[sid]
        use['dur']=field(spells[sid],'DurationMs')/1000
        assert use['dur']>0
        info['observed'][i]=use['dur']
        add(i,dict(onUse=use),f"Invocation · dégâts totaux mesurés sur {use['dur']:g} s")
    info['missing']={
        22332:'Invocation à 5 % · attaques du serviteur inconnues',
        9492:'Éclair possible · fréquence des issues inconnue',
        7734:'Sort aléatoire · probabilités inconnues',
        277910:'Effet de la graine non documenté par la référence',
        12344:'Protection chromatique · déclenchement de quête non évalué',
        277844:'Double invoqué · dégâts non documentés',
    }
    # Keep ranged and mana rules for Hunter and Paladin without adding them to Rogue DPS.
    info['manaOnly']={}
    for i,sid in [(2824,29502),(285277,1318068),(285278,1318121)]:
        base=points(sid)
        half=base*field(spells[sid],'Variance')/2
        hit(i,sid,'rangedAuto','Tir automatique uniquement',min=base-half,max=base+half)
        info['manaOnly'][i]=True
    add(17943,dict(procs=[dict(kind='mana',hears='weapon',ppm=byid[17943]['itemEffects'][0]['proc']['ppm'],
        amount=points(21951,'E_ENERGIZE'),spell=21951)]),'32 mana par effet · ×3 sur élémentaire de terre')
    add(13503,dict(manaPotion=field(spells[17619],'BasePoints')/100),'Potions de mana améliorées de 20 %')
    info['manaOnly'].update({17943:True,13503:True})
    add(276743,dict(bleedStrength=field(spells[1314784],'BasePoints')),'+38 Force si le porteur subit un saignement')
    # items_sets.go defiasJuggernautCrit: landed hits of either hand, priced on the weapon that hit.
    # tools/areas.py holds its swamp factor. `shared` also gives the bonus to the two mana classes.
    trigger,crit=spells[1324684],spells[1324683]
    assert 'ProcChancePPM' in trigger and 'A_MOD_CRIT_PCT,' in crit
    out.append('DeltaSimItems.sets[2136]='+lua(dict(name="Defias Enforcer's Garb",shared=True,bonuses={5:dict(procs=[dict(spell=1324683,
        label='Defias Juggernaut',hears=melee,ppm=field(trigger,'RPPM'),icd=field(trigger,'ICDMs')/1000,kind='buff',
        stats=dict(crit=points(1324683,'A_MOD_CRIT_PCT')),dur=field(crit,'DurationMs')/1000)])})))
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
    explicit.update({
        'Endurance du groupe, sans dégâts':[10030],
        'Défense du porteur pendant 5 s':[8223],
        'Blessures ou mana du porteur, hors rotation':[4984,11808],
        'Mobilité ou contrôle de la cible':[273084,275009,13198,284231,286556,278939],
        'Durée du repas, métier ou résurrection':[5199,7720,277950],
        'Soin, protection ou riposte sans coup reçu':[280065,219326,6629,273041],
        'Tir à distance hors rotation du Voleur':[2824,285277,285278,284050],
        'Mana hors rotation du Voleur':[17943,13503],
    })
    for id in info['missing']:info['out'].pop(id,None)
    for reason,ids in explicit.items():
        for id in ids:info['out'][id]=reason
    info['enchOut']={44:'Absorption',63:'Absorption',8220:'Absorption',7223:'Riposte uniquement en cas de coup reçu',1899:'Réduit les dégâts de la cible',8216:'Bonus d’esprit',8217:'Aucune variante pour le Voleur',8721:'Soin après esquive ou parade',8726:'Liaison d’esprits, sans bonus offensif direct'}
    info['enchTips']={7940:'+120 Force pendant 20 s · fréquence à renseigner',7942:'7 % sur poison · +70 puissance des sorts pendant 20 s',7210:'Dégâts de Nature contre les mécaniques · déclenchement partiel'}
    out.append('DeltaSimEffectInfo='+lua(info))
    return out
