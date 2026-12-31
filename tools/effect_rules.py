"""Translate resolved WoWSims spell rows. Keep missing trigger rates unset."""
import re
from source_rows import restarts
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
        return dict(spell=e['buffId'],dur=e.get('effectDurationMs',0)/1000,cd=u['cooldownMs']/1000,category=u.get('categoryId'),categoryCd=max(0,u.get('categoryCooldownMs',0))/1000,
                    restarts=restarts(spells[e['buffId']].splitlines()[0]) or None)|kw
    melee=dict(mhWhite=True,ohWhite=True,mhSpecial=True,ohSpecial=True)
    # Three pieces hear the shots too, by the mask of their trigger (stat_bonus_procs_auto_gen.go): these two, and Heart of
    # Wyrmthalak in Items.lua.
    ranged=melee|dict(bowWhite=True,bowSpecial=True)
    school={1:"Physical",2:"Holy",4:"Fire",8:"Nature",16:"Frost",32:"Shadow",36:"Shadowflame",64:"Arcane"}
    # Only weapon-bound spells roll on their wielder's individual hand.
    manual={1728,5426,5616,9386,9511,11603,17002,18671,273003,274952,278665,280573,282700,284667,276786,9419,274647,278990}
    for i in sorted(manual|{1265,2942,4446,6472,6681,6904,8225,9453,12621,13032,13361,5197}):
        row=byid[i];e=row['itemEffects'][0];sid=e['buffId'];data=spells[sid]
        proc=e['proc']
        ppm=proc.get('ppm')
        # Four listeners store their PPM on the *trigger*, not the fired spell.
        if i in (9419,274647,280573,278990):
            trigger={9419:1293980,274647:1294644,280573:1309322,278990:1309320}[i]
            assert str(trigger) in e['buffName'] and str(sid) in spells[trigger]
            ppm=field(spells[trigger],'RPPM')
            assert ppm>0 and 'ProcChancePPM' in spells[trigger]
        source='weapon'
        if i in (9419,274647,278990):source='spell'
        if i==280573:source=ranged
        rule=dict(spell=sid,label=row['name'],kind='damage',hears=source,ppm=ppm,icd=proc.get('icdMs',0)/1000)
        if not ppm:
            info['rate'][i]=True
            rule.update(rateKey=i)
        if i in (9419,274647,278990):rule['harmfulCast']=True
        if i in (280573,278990):rule['mob']=2
        # It hears every landing, those that deal nothing included (items_trinkets.go, ZeroDamageLandings).
        if i==280573:rule['lands']=True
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
    # WoWSims items_trinkets.go: 12766 creates the area, 1300240 has no defense type: each pulse lands and crits at the
    # class's base chance alone, zero for a Rogue. The final boundary is excluded.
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
        # A spell cast again at each pulse rolls its hit and its critical each time; a damage over time lands once.
        use=make_use(i,custom='periodic',period=per,ticks=n,damage=base)
        use['pulses']='A_PERIODIC_TRIGGER_SPELL,' in spells[use['spell']]
        # Without a defense type it always lands, and crits at the class's base chance alone (shared_utils.go, procDamageSpell).
        if use['pulses'] and not field(spells[int(field(spells[use['spell']],'TriggerID'))].splitlines()[0],'DefenseType'):use['plain']=True
        # They burn what stands within ten yards of who wears them: nothing for who shoots from afar.
        if i in (744,14134):use['near']=True
        add(i,dict(onUse=use),f'{n} × {base} dégâts de feu'+(' · tout près de toi, donc jamais de loin' if use.get('near') else ''))
    for i,sid in [(10725,13166),(13353,17490),(17067,17490),(13382,6251),(16022,19804)]:
        dur=field(spells[sid],'DurationMs')/1000
        add(i,dict(onUse=make_use(i,custom='guardian',summon=sid,dur=dur)),f'Gardien temporaire · {dur:g} s (estimation)')
    add(10847,dict(procs=[dict(kind='whelp',hears='weapon',ppm=4.5,icd=45,spell=13049)]),'Dragonnet · 15 s, recharge 45 s (estimation)')
    add(278264,{},'+2 % toucher de la main gauche')
    add(278501,{},'+6 % critique sous 25 % de vie de la cible')
    add(11905,dict(onUse=make_use(11905,custom='damage',damage=150,width=37,physical=True,minRange=8)),'113 à 187 dégâts · à 8 mètres au moins, donc jamais au corps à corps')
    # One charge: the next blow spends it, 0.6 s later on average (spell_data_aura.go, AttachChargeSpender).
    add(272438,{},'+5 % critique sur le prochain coup seulement · trop peu pour compter')
    add(867,{},'15 % par coup · 112 dégâts sacrés, triplés contre les morts-vivants · 20 s')
    # A poison is a proc: an aura hears it only when it can proc from procs, Wrath of Cenarius alone (Extras.lua).
    add(22268,{},'8 % par sort hostile, pas par poison · +35 puissance des sorts, doublée contre les draconiens')
    add(21190,{},'5 % par poison qui touche · +132 puissance des sorts pendant 10 s')
    for i,ppm,damage,spread,both,icd in [(260205,2.95,75,6,True,0),(269741,1.6,105,21,True,0),(278304,2.65,154,31,False,.1),(17780,1.8,112,0,False,.1),(5028,2,56,0,False,0)]:
        rule=dict(hears='both' if both else 'spell',kind='damage',ppm=ppm,icd=icd,magic=True,canCrit=True,min=damage-spread,max=damage+spread,spell=byid[i]['itemEffects'][0]['buffId'])
        # items_trinkets.go, furbolgs: the brooch only stings them, family 15.
        if i==269741:rule['onlyFamily']=15
        add(i,dict(procs=[rule]),f'{damage} dégâts · {ppm:g} déclenchements/min'+(' · contre les Furbolgs' if i==269741 else ''))
    # Use the actual damage row, including when the tooltip points to another item.
    def points(spell,kind='E_SCHOOL_DAMAGE'):
        return field(next(line for line in spells[spell].splitlines() if kind+',' in line),'BasePoints')
    def hit(i,sid,hears,tip,**opts):
        v=points(sid)
        assert v>0
        rule=dict(spell=sid,label=byid[i]['name'],kind='damage',hears=hears,magic=True,
                  school=school[field(spells[sid],'School')],min=v,max=v,chance=1,canCrit=True)
        rule.update(opts)
        add(i,dict(procs=[rule]),tip)
    hit(273840,1292675,ranged,'2 Ombre par impact · ×4 contre les Murlocs',
        family=14,multiplier=points(1292674,'E_APPLY_AURA'))
    # They hear every landing, those that deal nothing included (items_armor.go, ZeroDamageLandings).
    hit(10760,1293782,melee,'4 Nature par impact contre les porcins',onlyFamily=7,lands=True)
    hit(274159,1293333,melee,'2 Nature par frappe sur la cible · retour sur soi exclu')
    hit(7682,1293429,'weapon','Feu par frappe · +1 par cumul, 10 cumuls pendant 10 s',
        aura=True,torture=True,canCrit=False,stacks=field(spells[1293451],'MaxStack'),dur=field(spells[1293451],'DurationMs')/1000)
    eye=spells[1311505]
    hit(280032,1315996,'both','15 % par dégât, périodiques compris · 3 s · 75 % sur la cible · ×3 sur dinosaure',ticks=True,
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
        286014:'Invocation de Ravenlock · dégâts non documentés',
    }
    # Keep ranged and mana rules for Hunter and Paladin without adding them to Rogue DPS.
    info['manaOnly']={}
    # What a spell rolls on, by its defense type: 1 the spells' table, 2 the special attacks', 3 the shots' (shared_utils.go, damageOutcome).
    def table(sid):
        kind=int(field(spells[sid].splitlines()[0],'DefenseType'))
        return dict(magic=True) if kind==1 else dict(magic=False,ranged=True) if kind==3 else dict(magic=False)
    for i,sid in [(2824,29502),(285277,1318068),(285278,1318121)]:
        base=points(sid)
        half=base*field(spells[sid],'Variance')/2
        hit(i,sid,'rangedAuto','Tir automatique uniquement',min=base-half,max=base+half,**table(sid),**(dict(aside=True) if i==2824 else {}))
        info['manaOnly'][i]=True
    # The effect of a bow, of a crossbow or of a gun: only a Hunter shoots in his fights. It starts with each shot that lands
    # and with Serpent Sting, never with another effect (counted in the logs of the reference). The one of 13040 is an aura:
    # it only hears what deals damage. `aside`: written by hand in the reference, no talent for shots strengthens it.
    for i,row in sorted(byid.items()):
        if row.get('rangedWeaponType') not in (1,2,3) or i in info['tips'] or i==278219:continue
        for e in row.get('itemEffects',[]):
            ppm=e.get('proc',{}).get('ppm')
            if not ppm:continue
            sid={13040:29640}.get(i,e['buffId']);data=spells[sid];head=data.splitlines()[0]
            rule=dict(spell=sid,label=row['name'],kind='damage',hears=dict(bowWhite=True,bowSpecial=True) if i==13040 else 'weapon',ppm=ppm,
                school=school[field(data,'School')],canCrit=True,**table(sid))
            tip=[]
            for line in data.splitlines():
                base=field(line,'BasePoints')
                if 'E_SCHOOL_DAMAGE,' in line:
                    half=base*field(line,'Variance')/2
                    rule.update(min=round(base-half,3),max=round(base+half,3));tip.append(f'{base:g} dégâts')
                if 'A_PERIODIC_DAMAGE,' in line:
                    period,lasts=field(line,'PeriodMs')/1000,field(data,'DurationMs')/1000
                    rule['dot']=dict(tick=base,period=period,dur=lasts);tip.append(f'{base:g} dégâts toutes les {period:g} s pendant {lasts:g} s')
                    # Its ticks are critical only when the row says so (attributes.go, PeriodicCanCrit).
                    if not int((re.search(r'\b8: (0x[0-9a-f]+)',head) or [0,'0x0'])[1],16)&0x200:rule['steady']=True
            if not tip:continue
            if i==13040:rule['aside']=True
            if i==278957:rule['mixed']=True
            family=re.search(r'VersusFamilies: \[\]int32\{(\d+)\}',head)
            if family:
                rule.update(family=int(family[1]),multiplier=field(next(l for l in data.splitlines() if ' Index: 1,' in l),'BasePoints'))
            add(i,dict(procs=[rule]),' + '.join(tip)+f' · {ppm:g} déclenchements/min')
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
        label='Defias Juggernaut',hears=melee,lands=True,ppm=field(trigger,'RPPM'),icd=field(trigger,'ICDMs')/1000,kind='buff',
        stats=dict(crit=points(1324683,'A_MOD_CRIT_PCT')),dur=field(crit,'DurationMs')/1000)])})))
    # Where the rows of Items.lua are not what the reference plays. aura: an aura of the weapon, which only hears blows
    # that deal damage. dots: also hears a damage over time as it starts (spell data, RequireDamageComponent). lands: hears
    # all that lands. now: starts with the blow instead of 10 ms later (items_weapons.go, Felstriker).
    def fix(i,**v):out.append(f'for k,v in pairs({lua(v)}) do DeltaSimItems.items[{i}].procs[1][k]=v end')
    fix(12791,dot=dict(tick=2*field(next(l for l in spells[1300787].splitlines() if 'A_PERIODIC_DAMAGE,' in l),'BasePoints'),period=1,dur=7)) # twice from behind
    fix(11635,wears=dict(amount=-points(13526,'A_MOD_ARMOR_NO_MODS'),dur=field(spells[13526],'DurationMs')/1000)) # the poison takes armor too
    # Weapons for two hands: a wound that takes armor too, a second blow five seconds later that a new one does not put off, a
    # drain that never misses (items_weapons.go).
    fix(17766,wears=dict(amount=100,dur=30))
    fix(9372,dot=dict(tick=159,period=5,dur=5,keeps=True))
    fix(14541,alwaysHits=True,plain=True)
    fix(12590,now=True,dur=field(spells[16551],'DurationMs')/1000+.01)
    fix(274603,hears='weapon',aura=True)
    for i in (17111,19289):fix(i,dots=True)
    # Every blow of Iceblade Hacker chills, beside its bolt.
    chill=points(1298414)
    out.append('table.insert(DeltaSimItems.items[13952].procs,'+lua(dict(spell=1298414,label='Iceblade Hacker',hears='weapon',chance=1,
        kind='damage',school='Frost',canCrit=True,alwaysHits=True,aura=True,min=chill,max=chill))+')')
    # Ragged John's Neverending Cup only takes strength away: the reference never drinks it.
    out.append('DeltaSimItems.items[15873]=nil')
    # Set bonuses of items_sets.go that are no plain statistic. Wildheart Raiment's energy is one that the reference itself
    # asks to see in the game on a Rogue.
    white=dict(mhWhite=True,ohWhite=True)
    def bonus(i,name,steps):
        out.append(f'DeltaSimItems.sets[{i}]='+lua(dict(name=name,bonuses={n:dict(procs=[dict(spell=s,**v)]) for n,(s,v) in steps.items()})))
    bonus(65,"Spider's Kiss",{2:(17333,dict(label="Spider's Kiss",hears=melee,chance=field(spells[17332],'ProcChance')/100,kind='armor',
        amount=-points(17333,'A_MOD_ARMOR_NO_MODS'),stacks=1,dur=field(spells[17333],'DurationMs')/1000,category='item'))})
    bonus(161,'Defias Leather',{4:(1292029,dict(label='Devious Strike',hears=white,chance=field(spells[1292028],'ProcChance')/100,kind='damage',
        school='Physical',canCrit=True,dot=dict(tick=points(1292029,'A_PERIODIC_DAMAGE'),period=1,dur=field(spells[1292029],'DurationMs')/1000)))})
    bonus(185,'Wildheart Raiment',{5:(27784,dict(label="Nature's Bounty",hears=white,ppm=field(spells[450608],'RPPM'),kind='energy',
        amount=points(27784,'A_PERIODIC_ENERGIZE'),period=1,dur=field(spells[27784],'DurationMs')/1000))})
    # sim/rogue/item_sets.go: a critical strike of one of three techniques gives energy, Eviscerate can make the next one
    # critical, 5 % a point.
    out.append('DeltaSimItems.sets[524]='+lua(dict(name='Bonescythe Armor',bonuses={
        4:dict(procs=[],mods=[dict(kind='headRush',value=points(28813,'E_ENERGIZE'),spells=['Backstab','SinisterStrike','Hemorrhage'])]),
        8:dict(procs=[],mods=[dict(kind='flaw',value=field(spells[28814],'PointsPerResource'),spells=['Backstab','SinisterStrike','Hemorrhage'])])})))
    bonus(2071,'Teachings of the Furbolgs',{2:(1294071,dict(label='Ferocity of the Barkskin',hears=melee,chance=field(spells[1294087],'ProcChance')/100,
        kind='buff',stats=dict(ap=points(1294071,'A_MOD_ATTACK_POWER')),dur=field(spells[1294071],'DurationMs')/1000))})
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
        'Blessures ou mana du porteur, hors rotation':[4984,11808,15873],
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
    info['enchTips']={7940:'+120 Force pendant 20 s · fréquence à renseigner',7942:'7 % par sort, pas par poison · +70 puissance des sorts pendant 20 s',7210:'Dégâts de Nature contre les mécaniques, par sort lancé, pas par poison'}
    out.append('DeltaSimEffectInfo='+lua(info))
    return out
