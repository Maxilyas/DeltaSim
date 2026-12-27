"""Build the French comparison report, the list of effects and the reproducible, self-tested addon ZIP.

    python tools/package.py            everything: the report, then the archive and every suite on it
    python tools/package.py --report   VALIDATION.md, EFFETS.csv and the table of ETAT.md alone, a few seconds"""
import csv, hashlib, io, json, os, re, subprocess, sys
from pathlib import Path
from statistics import mean

root=Path(__file__).resolve().parents[1]
os.chdir(root)
toc=Path('DeltaSim/DeltaSim.toc')
data=toc.read_text(encoding='utf-8-sig')
version=re.search(r'## Version: ([0-9.]+)',data)[1]
sys.path.insert(0,str(root/'tests'))
from check import runtime
g=runtime().globals()
db,profiles=g.DeltaSimCatalog,g.DeltaSimProfiles
rev=Path('DeltaSim/Catalog.lua').read_text(encoding='utf8').split()[4]
assert re.fullmatch('[a-f0-9]{40}',rev)
sys.path.insert(0,str(root/'tools'))
import proof
assert proof.fresh(),'Run tools/proof.py: the results changed'
rows=json.loads(Path('tests/comparison.json').read_text(encoding='utf8'))
assert len(rows)==28 and all(x['n']==x['wowN']==1000 and not x['stats'] for x in rows)
def delta(x):return 100*(x['dps']/x['wow']-1)
def fr(value,sign=False):
    return (format(value,'+.2f' if sign else '.2f')).replace('.',',')
changes=list(map(delta,rows))
assert max(map(abs,changes))<2
# Compare the damage source by itself so the rest of the rogue's DPS cannot hide a missing effect.
era_refs=json.loads(Path("tests/reference_eranikus.json").read_text(encoding="utf-8"))
assert [r['Name'] for r in era_refs]==['Eranikus','Eranikus (Troll)']
eras=[]
for ref_case in era_refs:
    assert ref_case['N']==1000
    b=profiles.preset(3,True)
    assert profiles.equip(b,13,10455) is True
    p=profiles.build(b)
    p.durationVariation=0
    p.target.mob=6
    if ref_case['Name']=='Eranikus (Troll)':p.target.family=9
    result=g.DeltaSimEngine.Run(p,ref_case['N'],12345)
    source=result.abilities['Chained Essence of Eranikus']
    go=ref_case['Actions']['1300240'][1]
    assert ref_case['Actions']['item_id:10455'][0]==source.casts==1
    assert go>0 and abs(source.dps/go-1)<.02 and abs(result.dps/ref_case['Dps']-1)<.02
    eras.append((source.dps,go))
    print(ref_case['Name'], 'Lua / Go', source.dps,go,'total',result.dps,ref_case['Dps'])
assert all(abs(doubled-2*normal)<1e-8 for normal,doubled in zip(*eras))
partial=[('Objet',k,v.name) for k,v in db['items'].items() if profiles.partialItem(k)]
partial.extend(('Enchantement',e.id,e.name) for e in db.enchants.values() if profiles.partialEnchant(e))
meta=g.DeltaSimEffectInfo
with open('tests/effects-0.3.0.csv',encoding='utf-8-sig',newline='') as f:
    inventory=list(csv.reader(f,delimiter=';'))[1:]
review=io.StringIO(newline='')
writer=csv.writer(review,delimiter=';')
writer.writerow(['Type','ID objet ou effet','Nom WoWSims','État pour le Voleur','Détail'])
from collections import Counter
counts=Counter()
unresolved=set()
for kind,number,name in inventory:
    key=int(number)
    item=kind=='Objet'
    manual=meta.rate[key] if item else key==7940
    observed=item and meta.observed[key]
    missing=item and meta.missing[key]
    outside=(meta.out if item else meta.enchOut)[key]
    tip=(meta.tips if item else meta.enchTips)[key]
    state='Dégâts à mesurer' if observed else 'Fréquence à renseigner' if manual else 'Hors rotation' if outside else 'Modélisé' if tip else 'Non simulé'
    counts[state,kind]+=1
    if manual or observed or not(tip or outside): unresolved.add((kind,key))
    writer.writerow([kind,key,name,state,missing or outside or tip or 'Statistiques permanentes uniquement'])
assert unresolved=={(k,i) for k,i,_ in partial}
Path('EFFETS.csv').write_bytes(review.getvalue().encode('utf-8-sig'))
ref='https://github.com/wowsims/forever/tree/'+rev;code=ref.replace('/tree/','/blob/')
loot=json.loads(Path("tests/loot_comparison.json").read_text(encoding="utf-8"))
# The Lua gain is a paired estimate with its own 95 % margin; the reference gain is the difference of
# two independent 2 000-fight means. Allow 2 DPS of model error on top of the sampling margin.
assert len(loot)==7 and all(abs(e["delta"]-e["go_delta"])<2+e["margin"] for e in loot)
assert loot[1]["delta"]>0>loot[2]["delta"] and loot[6]["delta"]>loot[5]["delta"]>0
# Off-hand Crusader: the reference finds no gain. The model's estimate depends on the seed at 2 000 fights
# so only the size of the disagreement is bounded here. See tests/loot_reference.py --offhand.
assert abs(loot[4]["delta"]-loot[4]["go_delta"])<2+loot[4]["margin"]
names=["Combat SS pré-raid","Deathbringer en main droite","Deathbringer en main gauche","Deathbringer avec Croisé en main droite","Deathbringer avec Croisé en main gauche","Band of Fallen Ambition en anneau 1","Band of Fallen Ambition en anneau 2"]
sample_rows="\n".join(f"| {name} | {fr(e['go'])} | {fr(e['lua'])} | {fr(e['go_delta'],True)} | {fr(e['delta'],True)} ± {fr(e['margin'])} |" for name,e in zip(names,loot))
sets=json.loads(Path("tests/set_comparison.json").read_text(encoding="utf-8"))
assert len(sets)==6 and all(q["n"]==1000 and abs(q["lua"]/q["go"]-1)<.02 for q in sets)
set_rows="\n".join(f"| {q['name']} | {fr(q['hit'])} % | {q['ap']} | {fr(q['energy'])} | {fr(q['go_energy'])} | {fr(q['lua'])} | {fr(q['go'])} |" for q in sets)
captures=json.loads(Path("tests/capture_comparison.json").read_text(encoding="utf-8"))
assert len(captures)==5 and all(q["n"]==5000 and abs(q["lua"]/q["go"]-1)<.02 for q in captures)
assert captures[2]["ap"]-captures[0]["ap"]==18 and captures[1]["ap"]==captures[3]["ap"]
capture_rows=[]
for i,j,item,target in [(0,1,"Imperial Red Mantle","Générique"),(2,3,"Imperial Red Mantle","Draconien"),(0,4,"Wanderer’s Cloak of Power","Générique")]:
    lua,go=[captures[j][k]-captures[i][k] for k in ("lua","go")]
    assert abs(lua-go)<3
    capture_rows.append(f"| {item} | {target} | {fr(lua,True)} | {fr(go,True)} |")
capture_rows="\n".join(capture_rows)
plan=json.loads(Path("tests/planner_comparison.json").read_text(encoding="utf-8"))
assert len(plan)==12 and all(q["n"]==1000 and abs(q["pct"])<2 for q in plan)
plan_rows="\n".join(f"| {q['name']} | {fr(q['lua'])} | {fr(q['go'])} | {fr(q['pct'],True)} % |" for q in plan)
mana=json.loads(Path("tests/combat_results.json").read_text(encoding="utf-8"))
# The references of the Warrior hold 5 000 fights a case, the others 1 000.
def played(x):return x['n']==1000 and x['wowN']==(5000 if x['token']=='WARRIOR' else 1000)
assert len(mana)==95 and all(x['revision']==rev and played(x) for x in mana)
from status import BUILDS as labels,OUTFITS as tiers,CASTERS as caster_names,SECOND,second
pets=json.loads(Path("tests/pet_results.json").read_text(encoding="utf-8"))
assert len(pets)==19 and all(x['revision']==rev and x['n']==x['wowN']==500 for x in pets)
pet_rows="\n".join(f"| {x['name']} | {fr(x['pet'])} | {fr(x['ref'])} | {fr(x['petError'],True)} % | {fr(x['error'],True)} % |" for x in sorted(pets,key=lambda z:z['name']))
mana_summary=[]
swaps=[x for x in mana if 'delta' in x]
for key,label in (('HUNTER','Chasseur'),('PALADIN','Paladin'),('WARRIOR','Guerrier')):
    group=[abs(x['error']) for x in mana if x['token']==key]
    diff=[abs(x['delta']-x['reference']) for x in swaps if x['token']==key]
    mana_summary.append(f"| {label} | {len(group)} | {fr(mean(group))} % | {fr(max(group))} % | {fr(mean(diff))} DPS |")
mana_text="\n".join(mana_summary)
mana_rows="\n".join(f"| {labels[x['name']]} | {tiers[x['gear']]} | {x['duration']} s | {'Oui' if x['buffed'] else 'Non'} | {fr(x['lua'])} | {fr(x['go'])} | {fr(x['error'],True)} % |" for x in mana)
loot_rows="\n".join(f"| {labels[x['name']]} | {tiers[x['gear']]} | {fr(x['delta'],True)} | {fr(x['reference'],True)} | {fr(x['delta']-x['reference'],True)} |" for x in swaps)
multi=json.loads(Path("tests/multi_results.json").read_text(encoding="utf-8"))
assert len(multi)==81 and all(map(played,multi)) and all(x['revision']==rev for x in multi if 'revision' in x)
classes=(('ROGUE','Voleur'),('HUNTER','Chasseur'),('PALADIN','Paladin'),('WARRIOR','Guerrier'))
multi_summary="\n".join(
    f"| {label} | {len(g)} | {fr(mean(abs(x['error']) for x in g))} % | {fr(max(abs(x['error']) for x in g))} % | {fr(mean(abs(x['gain']-x['refGain']) for x in g))} DPS |"
    for key,label in classes for g in [[x for x in multi if x['token']==key and x['targets']>1]])
multi_rows="\n".join(
    f"| {labels.get(x['name'],x['name'])} | {x['targets']} | {fr(x['lua'])} | {fr(x['go'])} | {fr(x['error'],True)} % | {fr(x['gain'],True)} | {fr(x['refGain'],True)} |"
    for x in multi)
worst="\n".join(
    f"| {labels[x['name']]} | {tiers[x['gear']]} | {x['duration']} s | {'Oui' if x['buffed'] else 'Non'} | {fr(x['error'],True)} % |"
    for x in sorted(mana,key=lambda x:-abs(x['error']))[:8])
worst_swaps="\n".join(
    f"| {labels[x['name']]} | {tiers[x['gear']]} | {fr(x['delta'],True)} | {fr(x['reference'],True)} | {fr(x['delta']-x['reference'],True)} |"
    for x in sorted(swaps,key=lambda x:-abs(x['delta']-x['reference']))[:5])
varied=json.loads(Path("tests/varied_results.json").read_text(encoding="utf-8"))
assert len(varied)==95 and all(x['revision']==rev and played(x) for x in varied)
varied_text="\n".join(
    f"| {label} | {len(g)} | {fr(mean(abs(x['error']) for x in g))} % | {fr(max(abs(x['error']) for x in g))} % | {fr(mean(abs(x['delta']-x['reference']) for x in d))} DPS | {fr(max(abs(x['delta']-x['reference']) for x in d))} DPS |"
    for key,label in classes[1:] for g in [[x for x in varied if x['token']==key]] for d in [[x for x in g if 'delta' in x]])
# The classes that fight with spells: one target, changes of gear, several targets, lengths that vary (tests/casters.py).
spells={k:json.loads(Path("tests/caster_%sresults.json"%k).read_text(encoding="utf-8")) for k in ("","gear_","multi_","varied_")}
ways=json.loads(Path("tests/caster_ways_results.json").read_text(encoding="utf-8")) # talents and habits, one by one
assert len(ways)==36 and all(x['token']=='DRUID' and x['revision']==rev and x['n']==1000 and abs(x['error'])<2 for x in ways)
# How many of each, then the page of their rules, their builds in the words of the report, and what the cases are.
CASTERS={**dict(
    MAGE=([72,74,36,72],'MAGE.md',dict(arcane='Arcanes',arcane_fire='Arcanes et Feu',fire='Feu',ffb='Givrefeu',frost='Givre',frost_med='Givre, économe en mana'),
        f"Avec le [moteur du Mage]({ref}/sim/mage) et ses listes de priorités : six spécialisations, six peuples."),
    PRIEST=([35,64,6,35],'PRETRE.md',dict(shadow='Ombre'),
        f"Avec le [moteur du Prêtre]({ref}/sim/priest) et la seule liste que publie WoWSims, celle de l’Ombre : ses six peuples. Ses talents et ses choix de jeu, changés un par un, sont dans `tests/priest.py`.")),
    'PRIEST.smite':([35,63,6,35],'PRETRE.md#le-châtiment',dict(smite='Châtiment'),
        "WoWSims a publié des talents et une tenue pour lui jusqu’au 26 novembre 2026, jamais de liste de priorités. Celle d’ici ([`tools/kept/smite.siml`](tools/kept/smite.siml)) a été cherchée dans son moteur, et les deux moteurs la jouent. Ses talents et ses choix de jeu, changés un par un, sont dans `tests/smite.py`."),
    **dict(SHAMAN=([28,75,12,28],'CHAMAN.md',dict(tide='Totem de vague de mana',focus='Focalisation chamanique'),
        f"Avec le [moteur du Chaman]({ref}/sim/shaman) et la [liste de priorités]({code}/ui/specs/shaman/elemental/defaults.siml) de sa page : ses deux jeux de talents, ses cinq peuples."),
    DRUID=([23,61,6,23],'DRUIDE.md',dict(balance='Équilibre'),
        f"Avec le [moteur du Druide]({ref}/sim/druid) et la liste de priorités de la page Équilibre : ses quatre peuples. Ses talents et ses habitudes, changés un par un : {len(ways)} cas, {fr(mean(abs(x['error']) for x in ways))} % d’écart moyen."),
    WARLOCK=([75,85,30,75],'DEMONISTE.md',dict(aff_wrack='Affliction, Wrack',sm_ruin='Affliction et Destruction',demo_fire_brand='Démonologie, Feu',demo_shadow_brand='Démonologie, Ombre',destro='Destruction'),
        f"Avec le [moteur du Démoniste]({ref}/sim/warlock) et les listes de priorités de sa page : cinq façons de jouer, cinq peuples. Un changement remplace aussi un démon, ou la malédiction."))}
cast={t:{k:[x for x in v if x['token']==t] for k,v in spells.items()} for t in CASTERS}
assert list(CASTERS)==list(caster_names) and all([len(v) for v in cast[t].values()]==one[0] for t,one in CASTERS.items()),{t:[len(v) for v in cast[t].values()] for t in CASTERS}
assert all(x['token'] in CASTERS and x['revision']==rev and x['n']==1000 and 4000<=x['wowN']<=10000 and abs(x['error'])<2 for v in spells.values() for x in v)
def gap(cases,top=mean):return top(abs(x['error']) for x in cases)
def swaps_of(cases,top):
    gaps=[abs(x['delta']-x['reference']) for x in cases if x['delta'] or x['reference']]
    return fr(top(gaps))+' DPS' if gaps else '—'
def by_build(token,names):
    return "\n".join(
        f"| {label} | {fr(gap(a))} % | {fr(gap(a,max))} % | {swaps_of(b,mean)} | {swaps_of(b,max)} | {fr(gap(c))} % | {fr(gap(d))} % |"
        for key,label in [*([(None,'**Toutes**')] if len(names)>1 else []),*names.items()] for a,b,c,d in [[[x for x in v if key in (None,x['name']) and (k!='multi_' or x['targets']>1)] for k,v in cast[token].items()]])
caster_rows="\n".join(f"| {label} | {len(a[''])} | {fr(gap(a['']))} % | 0,50 % | {len(b)} | {fr(gap(b))} % |" for t,label in caster_names.items() for a in [cast[t]] for b in [[x for x in a['multi_'] if x['targets']>1]])
caster_text="\n\n".join(f"""## {caster_names[t]}

{text}

| Spécialisation | Une cible, écart moyen | Maximum | Changement de pièce, erreur moyenne | Maximum | Deux à huit cibles | Durée variable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{by_build(t,names)}""" for t,(_,_,names,text) in CASTERS.items())
# The second engine of a class: its usual cases, then its changes one by one (tests/enhancement_check.py and tests/cat_check.py, --save).
seconds={name:second(name) for name in SECOND}
assert all(x['revision']==rev and x['n']==3000 and 4000<=x['wowN']<=10000 and abs(x['error'])<1.5 for v in seconds.values() for l in v.values() for x in l)
second_rows="\n".join(f"| {label} | {len(a[''])} | {fr(gap(a['']))} % | 0,30 % | {len(b)} | {fr(gap(b))} % |" for name,(label,_) in SECOND.items() for a in [seconds[name]] for b in [[x for x in a['multi_'] if x['targets']>1]])
LISTS=(('','refs','Une cible : tenues, durées, avec et sans raid, peuples, une pièce changée'),('varied_','varied','Durée tirée à ± 5 s'),('multi_','multi','Une à huit cibles'),
    ('gear_','gear','Armes, bijoux, enchantements, huiles et ensembles, un par un'),('gear_','habits','Façon de jouer, groupe et adversaire, un changement à la fois'),('gear_','talents','Talents, un par un'))
STATES=dict(solo='Seul',raid='En raid',full='En raid, tout préparé')
def cases_text(name):
    """Every case of an engine whose changes stand among its cases."""
    a,b,c=(seconds[name][k] for k in ('','multi_','varied_'));d=[abs(x['delta']-x['reference']) for x in a if 'delta' in x];many=[x for x in b if x['targets']>1]
    lines="\n".join(f"| {x['label']} | {STATES[x['state']]} | {x['duration']} s | {fr(x['dps'])} | {fr(x['wow'])} | {fr(x['error'],True)} % |" for x in a)
    return f"""| Une cible, écart moyen | Maximum | Changement de pièce, erreur moyenne | Maximum | Deux à huit cibles | Durée variable |
| ---: | ---: | ---: | ---: | ---: | ---: |
| {fr(gap(a))} % | {fr(gap(a,max))} % | {fr(mean(d))} DPS | {fr(max(d))} DPS | {fr(gap(many))} % | {fr(gap(c))} % |

| Cas | Combat | Durée | DeltaSim | WoWSims | Écart |
| --- | --- | ---: | ---: | ---: | ---: |
{lines}"""
def second_text(name):
    text=[]
    for file,kind,label in LISTS:
        group=[x for x in seconds[name][file] if x['list']==kind];swapped=[abs(x['delta']-x['reference']) for x in group if 'delta' in x]
        text.append(f"| {label} | {len(group)} | {fr(gap(group))} % | {fr(gap(group,max))} % | {fr(mean(swapped))+' DPS' if swapped else '—'} |")
    return "\n".join(text)
KINDS="""| | Cas | Écart absolu moyen | Maximum | Erreur sur ce que rapporte le changement |
| --- | ---: | ---: | ---: | ---: |
"""
INTRO=dict(enhancement='Avec la liste de priorités de sa page, sans le second jeu d’armes qu’elle garde de côté. 3 000 combats de DeltaSim par cas, 5 000 à 10 000 de WoWSims.',
    cat='Avec la seule liste de priorités de sa page, qui suit les talents, l’idole et la durée du combat, pour ses deux jeux de talents. 3 000 combats de DeltaSim par cas, 4 000 de WoWSims.')
second_texts="\n\n".join(f"""## {label}

{INTRO[name]} Ses règles et ses limites : [{label}](docs/{page}).

{KINDS+second_text(name) if 'gear_' in seconds[name] else cases_text(name)}""" for name,(label,page) in SECOND.items())
caster_pages=", ".join(f"[{caster_names[t]}](docs/{page})" for t,(_,page,_,_) in CASTERS.items())
caster_pages+="".join(f", [{label}](docs/{page})" for label,page in SECOND.values())
goals=[*((label,gap(cast[t]['']),.50) for t,label in caster_names.items()),*((label,gap(seconds[name]['']),.30) for name,(label,_) in SECOND.items()),("Voleur",mean(abs(delta(x)) for x in rows),.30),
    ("Chasseur",mean(abs(x['error']) for x in mana if x['token']=='HUNTER'),.50),
    ("Paladin",mean(abs(x['error']) for x in mana if x['token']=='PALADIN'),.50),
    ("Guerrier",mean(abs(x['error']) for x in mana if x['token']=='WARRIOR'),.50)]
missed=[name for name,value,goal in goals if value>goal]
verdict="Les objectifs de travail à une cible sont atteints, avec peu de marge." if not missed else "Objectif à une cible non atteint : "+", ".join(missed)+"."
rogue_rows="\n".join(f"| {x['name']} | {fr(x['wow'])} | {fr(x['dps'])} | {fr(delta(x),True)} % | {fr(y['wow'])} | {fr(y['dps'])} | {fr(delta(y),True)} % |" for x,y in zip(rows[:14],rows[14:]))
assert all(x['name']==y['name'] and not x['raid'] and y['raid'] for x,y in zip(rows[:14],rows[14:]))
note=f"""# DeltaSim {version} • Comparaisons avec WoWSims Forever

DeltaSim rejoue dans le jeu les règles de [WoWSims Forever]({ref}), le simulateur de la communauté, à la révision `{rev}`. Ce rapport compare les deux moteurs sur les mêmes personnages et les mêmes combats. Il est écrit par `tools/package.py` à partir des fichiers de résultats de `tests/`. Tout est joué hors jeu, sous Lua 5.1 : aucune de ces valeurs n’est une mesure sur le client.

## En bref

| Classe | Cas à une cible | Écart absolu moyen | Objectif de travail | Cas à plusieurs cibles | Écart absolu moyen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Voleur | {len(rows)} | {fr(mean(abs(delta(x)) for x in rows))} % | 0,30 % | {sum(x['token']=='ROGUE' and x['targets']>1 for x in multi)} | {fr(mean(abs(x['error']) for x in multi if x['token']=='ROGUE' and x['targets']>1))} % |
| Chasseur | {sum(x['token']=='HUNTER' for x in mana)} | {fr(mean(abs(x['error']) for x in mana if x['token']=='HUNTER'))} % | 0,50 % | {sum(x['token']=='HUNTER' and x['targets']>1 for x in multi)} | {fr(mean(abs(x['error']) for x in multi if x['token']=='HUNTER' and x['targets']>1))} % |
| Paladin | {sum(x['token']=='PALADIN' for x in mana)} | {fr(mean(abs(x['error']) for x in mana if x['token']=='PALADIN'))} % | 0,50 % | {sum(x['token']=='PALADIN' and x['targets']>1 for x in multi)} | {fr(mean(abs(x['error']) for x in multi if x['token']=='PALADIN' and x['targets']>1))} % |
{caster_rows}
{second_rows}
| Guerrier | {sum(x['token']=='WARRIOR' for x in mana)} | {fr(mean(abs(x['error']) for x in mana if x['token']=='WARRIOR'))} % | 0,50 % | {sum(x['token']=='WARRIOR' and x['targets']>1 for x in multi)} | {fr(mean(abs(x['error']) for x in multi if x['token']=='WARRIOR' and x['targets']>1))} % |

{verdict} Une moyenne ne garantit pas un verdict : les cas défavorables, les écarts entre pièces et les combats à plusieurs cibles comptent autant.

**Comment lire ces nombres.**

- Un écart est celui de DeltaSim, en part du résultat de WoWSims.
- DeltaSim joue 1 000 combats par cas. WoWSims aussi, sauf pour le Guerrier (5 000) et les classes qui lancent des sorts (4 000 à 10 000). Le Chaman Amélioration et le Druide Chat en ont 3 000, contre 4 000 à 10 000. Le hasard seul explique 0,1 à 0,4 % d’écart.
- Chaque cas a sa propre graine, tirée de son nom. Une seule pour tous ferait bouger tous les écarts ensemble ([pourquoi](docs/MOTEUR.md#écart-avec-wowsims)).
- « Pré-raid » et « Phase 1 » sont les tenues que publie WoWSims. « Buffs » : les améliorations d’un raid.
- Les règles de chaque classe, et ce qui n’est pas expliqué : [Voleur, Chasseur, Paladin](docs/VOLEUR-CHASSEUR-PALADIN.md), [Guerrier](docs/GUERRIER.md), {caster_pages}.

### Les cas les moins bons

À une cible, pour le Chasseur, le Paladin et le Guerrier :

| Rotation | Équipement | Durée | Buffs | Écart |
| --- | --- | ---: | --- | ---: |
{worst}

Quand une seule pièce change :

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
{worst_swaps}

### Durée variable

Les mêmes {len(varied)} cas avec une durée tirée à ± 5 secondes, comme l’addon le fait par défaut (`tests/varied_check.py`).

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les changements de pièce | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
{varied_text}

## Combats à plusieurs cibles

Profils pré-raid avec buffs, 180 secondes, 1 à 8 cibles identiques présentes pendant tout le combat, 1 à 4 pour le Voleur. Le gain est l’écart avec le cas à une cible du même moteur. WoWSims n’a ni renforts temporaires ni pause : ces deux réglages n’ont aucune référence.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur le gain |
| --- | ---: | ---: | ---: | ---: |
{multi_summary}

| Profil | Cibles | DPS DeltaSim | DPS WoWSims | Écart | Gain DeltaSim | Gain WoWSims |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{multi_rows}

## Chasseur, Paladin et Guerrier

Avec les moteurs [Chasseur]({ref}/sim/hunter), [Paladin]({ref}/sim/paladin) et [Guerrier]({ref}/sim/warrior) et leurs rotations d’origine. Un humain de niveau 60 face à une cible de niveau 63, 3 731 d’armure, affaiblie par le raid, sans consommables. Durée fixe.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les changements de pièce |
| --- | ---: | ---: | ---: | ---: |
{mana_text}

Les caractéristiques avant le combat sont les mêmes dans les {len(mana)} cas.

### Une pièce changée

La tenue pré-raid avec buffs, sur 180 secondes. Une seule pièce change, et garde l’enchantement de celle qu’elle remplace. Les deux moteurs donnent le même sens dans **{sum(x['delta']*x['reference']>0 for x in swaps)} cas sur {len(swaps)}**.

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
{loot_rows}

### Chaque combat

| Rotation | Équipement | Durée | Buffs | DPS DeltaSim | DPS WoWSims | Écart |
| --- | --- | ---: | --- | ---: | ---: | ---: |
{mana_rows}

### Les familiers du Chasseur

Maîtrise des bêtes pré-raid avec buffs, 180 secondes, 500 combats par moteur et par famille. Les deux colonnes de DPS mesurent le familier seul, sans les faucons : {fr(mean(abs(x['petError']) for x in pets))} % d’écart en moyenne. Le total compte le Chasseur, le familier et les faucons.

| Famille | DPS du familier DeltaSim | DPS du familier WoWSims | Écart du familier | Écart du total |
| --- | ---: | ---: | ---: | ---: |
{pet_rows}

## Les classes qui lancent des sorts

Pour chacune : la tenue d’avant les raids et celle de raid, seul, en raid ou avec tous les consommables de sa page, 45, 180 et 300 secondes. Les changements remplacent une ou plusieurs pièces de la première tenue. Les deux bijoux d’un même temps de recharge partent ici dans l’ordre de leurs emplacements, comme dans WoWSims.

{caster_text}

{second_texts}

## Voleur

Avec le [moteur du Voleur]({ref}/sim/rogue) et sa [rotation par défaut]({code}/ui/specs/rogue/dps/apls/default.apl.json). Sur {len(rows)} profils, l’écart absolu moyen est de **{fr(mean(map(abs,changes)))} %**, le maximum de **{fr(max(map(abs,changes)))} %** et l’écart signé moyen de {fr(mean(changes),True)} %.

| Profil | WoWSims sans raid | DeltaSim sans raid | Écart | WoWSims raid | DeltaSim raid | Écart |
|---|---:|---:|---:|---:|---:|---:|
{rogue_rows}

- Voleur humain de niveau 60, de dos face à une cible de niveau 63, 3 731 d’armure, 180 ± 5 secondes. Dans les deux séries, la cible subit Fracasser armure, Malédiction de témérité, Malédiction des éléments et Don d’Arthas, et les deux armes portent Poison instantané VI et Poison mortel IV, répartis selon le profil. La série « raid » ajoute les améliorations, les consommables et deux pierres à aiguiser.
- Les douze premiers profils suivent les [ensembles publiés]({code}/ui/specs/rogue/dps/presets.ts). Les deux variantes Death Mark + SnD associent les talents avec Débiter aux équipements Hemorrhage, et ont été jouées dans les deux moteurs.
- Onze caractéristiques sont vérifiées sur chaque profil, à 0,00001 près.

### Une pièce ou un ensemble à la fois

Toutes ces séries partent du profil Combat pré-raid en conditions de raid.

**Butin**, 2 000 combats par moteur. Les armes sans Croisé sont des témoins : l’addon garde toujours l’enchantement porté. L’écart le plus grand entre les deux gains est de {fr(max(abs(e["delta"]-e["go_delta"]) for e in loot))} DPS. Sur Deathbringer avec Croisé en main gauche, la référence elle-même n’est précise qu’à {fr(1.96*((loot[0]['go_sd']**2+loot[4]['go_sd']**2)/2000)**.5)} DPS près.

| Configuration | DPS WoWSims | DPS DeltaSim | Gain WoWSims | Gain DeltaSim et marge |
|---|---:|---:|---:|---:|
{sample_rows}

**Combats courts et effets**, 1 000 combats. Les quatre premières lignes durent 180, 45, 15 et 30 secondes. L’écart absolu moyen est de {fr(mean(abs(q['pct']) for q in plan))} %, le maximum de {fr(max(abs(q['pct']) for q in plan))} %.

| Configuration | DeltaSim | WoWSims | Écart |
|---|---:|---:|---:|
{plan_rows}

**Ensembles**, 1 000 combats. Deux pièces de Devilsaur donnent 2 % de toucher, quatre de Darkmantle rendent [20 points d’énergie]({code}/sim/common/forever/items_sets.go#L530-L581), six ajoutent 40 de puissance d’attaque.

| Pièces portées | Toucher | PA | Regains d’énergie DeltaSim | WoWSims | DPS DeltaSim | DPS WoWSims |
|---|---:|---:|---:|---:|---:|---:|
{set_rows}

**Une cape à suffixe et des épaules**, 5 000 combats : ce que change la pièce, contre deux sortes de cible.

| Remplacement | Cible | DeltaSim | WoWSims |
|---|---|---:|---:|
{capture_rows}

**Le nuage de Chained Essence of Eranikus**, 1 000 combats de 180 secondes. Neuf pulsations de 140 dégâts de Nature, doublées contre un Troll ([modèle]({code}/sim/common/forever/items_trinkets.go#L408-L441)). Le DPS du nuage seul :

| Cible | DeltaSim | WoWSims |
|---|---:|---:|
| Humanoïde | {fr(eras[0][0])} | {fr(eras[0][1])} |
| Troll | {fr(eras[1][0])} | {fr(eras[1][1])} |

### Les effets passés en revue

[EFFETS.csv](EFFETS.csv) donne l’état de {sum(counts.values())} effets de pièces et d’enchantements pour la rotation du Voleur.

| État de l’effet | Objets | Enchantements |
|---|---:|---:|
| Modélisé | {counts['Modélisé','Objet']} | {counts['Modélisé','Enchantement']} |
| Hors rotation : soin, défense, contrôle, tir | {counts['Hors rotation','Objet']} | {counts['Hors rotation','Enchantement']} |
| Fréquence à renseigner | {counts['Fréquence à renseigner','Objet']} | {counts['Fréquence à renseigner','Enchantement']} |
| Dégâts de l’invocation à mesurer | {counts['Dégâts à mesurer','Objet']} | {counts['Dégâts à mesurer','Enchantement']} |
| Non simulé | {counts['Non simulé','Objet']} | {counts['Non simulé','Enchantement']} |

**{sum(x[0]=='Objet' for x in partial)} objets et {sum(x[0]=='Enchantement' for x in partial)} enchantement** sont encore annoncés « À vérifier » dans l’addon ([ce qu’il manque](docs/VOLEUR-CHASSEUR-PALADIN.md#les-effets-qui-ne-sont-pas-comptés)). Un effet modélisé n’est pas toujours comparé seul à la référence : quatorze le sont (`tests/c3_reference.py`).

## Limites

- Ces comparaisons portent sur des personnages choisis. Elles ne garantissent rien sur une autre combinaison, ni sur un vrai combat.
- La marge qu’affiche l’addon décrit le hasard des combats, pas les erreurs du modèle. Un petit gain peut être plus faible qu’elles, même après beaucoup de combats.
- Le personnage frappe sans arrêt, au contact, sans se déplacer hors de sa rotation, et ne meurt pas.
"""
# Same bytes on every platform: the repository keeps CRLF and the archive is compared byte for byte.
Path('VALIDATION.md').write_bytes(note.replace('\r\n','\n').replace('\n','\r\n').encode('utf8'))
if '--report' in sys.argv:sys.exit(subprocess.run([sys.executable,'tools/status.py'],stdout=subprocess.DEVNULL).returncode)
# The archive itself is made by tools/archive.py: the release workflow builds the same one from the same files.
import archive
out=archive.build().relative_to(root)
# The archive against its sources, then in use: ten seconds, before the long list.
subprocess.run([sys.executable,'tests/archive_checks.py'],check=True)
# The same files as in the game: every suite reads the archive, not the working tree.
import suites
failed=suites.run(out)
if failed:sys.exit('Failed on the archive: '+', '.join(failed))
subprocess.run([sys.executable,'tools/status.py'],check=True,stdout=subprocess.DEVNULL)
print(out,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())

