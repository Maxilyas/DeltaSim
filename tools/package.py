"""Build the French validation note, coverage list and reproducible, self-tested addon ZIP."""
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
csvfile=io.StringIO(newline='')
w=csv.writer(csvfile,delimiter=';')
w.writerow(['Type','ID objet ou effet','Nom WoWSims'])
w.writerows(sorted(partial,key=lambda x:(x[0],x[2])))
Path('Effets-a-verifier.csv').write_bytes(csvfile.getvalue().encode('utf-8-sig'))

meta=g.DeltaSimEffectInfo
with open('tests/effects-0.3.0.csv',encoding='utf-8-sig',newline='') as f:
    inventory=list(csv.reader(f,delimiter=';'))[1:]
review=io.StringIO(newline='')
writer=csv.writer(review,delimiter=';')
writer.writerow(['Type','ID objet ou effet','Nom WoWSims',f'Prise en charge en {version}','Détail'])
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
timing=json.loads(Path('tests/speed.json').read_text())
variants=json.loads(Path('tests/variants.json').read_text())
assert len(timing['details'])==28 and all(row['n']==50 and not row['bad'] for row in timing['details'])
assert variants=={'total':928,'bad':0}
old,new=timing['ui']
a,b=[sum(t['times'][i] for t in timing['details']) for i in [0,1]]
ref='https://github.com/wowsims/forever/tree/'+rev
sheet=json.loads(Path('tests/sheet-speed.json').read_text())
prev,now=[q[0] for q in sheet]
assert prev['calls']==400 and now['calls']==200 and abs(prev['dps']-now['dps'])<1e-7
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
assert len(mana)==94 and all(x['revision']==rev and played(x) for x in mana)
labels=dict(mm='Précision',bm='Maîtrise des bêtes',sv='Survie distance',sv_melee='Survie mêlée',sv_weave='Survie hybride',unsealed_wrath='Vindicte',holy_shock='Horion sacré',fury='Fureur, deux armes',fury_2h='Fureur, arme à deux mains',arms='Armes')
tiers=dict(pre='Pré-raid',bis='Phase 1',weapon='Arme remplacée',no_trinket='Bijou retiré',no_chest='Torse retiré',offhand='Arme gauche remplacée',ring='Anneau remplacé',feet='Bottes remplacées',enchant='Enchantement d’arme retiré')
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
assert len(varied)==94 and all(x['revision']==rev and played(x) for x in varied)
varied_text="\n".join(
    f"| {label} | {len(g)} | {fr(mean(abs(x['error']) for x in g))} % | {fr(max(abs(x['error']) for x in g))} % | {fr(mean(abs(x['delta']-x['reference']) for x in d))} DPS | {fr(max(abs(x['delta']-x['reference']) for x in d))} DPS |"
    for key,label in classes[1:] for g in [[x for x in varied if x['token']==key]] for d in [[x for x in g if 'delta' in x]])
# The classes that fight with spells: one target, changes of gear, several targets, lengths that vary (tests/casters.py).
spells={k:json.loads(Path("tests/caster_%sresults.json"%k).read_text(encoding="utf-8")) for k in ("","gear_","multi_","varied_")}
assert [len(v) for v in spells.values()]==[72,74,36,72] and all(x['revision']==rev and x['n']==1000 and x['wowN']==4000 and abs(x['error'])<2 for v in spells.values() for x in v)
mage=dict(arcane='Arcanes',arcane_fire='Arcanes et Feu',fire='Feu',ffb='Givrefeu',frost='Givre',frost_med='Givre, économe en mana')
def gap(cases,top=mean):return top(abs(x['error']) for x in cases)
def swaps_of(cases,top):
    gaps=[abs(x['delta']-x['reference']) for x in cases if x['delta'] or x['reference']]
    return fr(top(gaps))+' DPS' if gaps else '—'
mage_text="\n".join(
    f"| {label} | {fr(gap(a))} % | {fr(gap(a,max))} % | {swaps_of(b,mean)} | {swaps_of(b,max)} | {fr(gap(c))} % | {fr(gap(d))} % |"
    for key,label in [(None,'**Toutes**'),*mage.items()] for a,b,c,d in [[[x for x in v if key in (None,x['name']) and (k!='multi_' or x['targets']>1)] for k,v in spells.items()]])
goals=[("Mage",gap(spells['']),.50),("Voleur",mean(abs(delta(x)) for x in rows),.30),
    ("Chasseur",mean(abs(x['error']) for x in mana if x['token']=='HUNTER'),.50),
    ("Paladin",mean(abs(x['error']) for x in mana if x['token']=='PALADIN'),.50),
    ("Guerrier",mean(abs(x['error']) for x in mana if x['token']=='WARRIOR'),.50)]
missed=[name for name,value,goal in goals if value>goal]
verdict="Les objectifs de travail à une cible sont atteints, avec peu de marge." if not missed else "Objectif à une cible non atteint : "+", ".join(missed)+"."
note=f"""# DeltaSim {version} • Comparaisons avec WoWSims Forever

## Lecture rapide

Références produites par le moteur Go de [WoWSims Forever]({ref}) à la révision `{rev}`, 1 000 combats par cas dans chaque moteur (5 000 pour les références du Guerrier), hors jeu sous Lua 5.1. Aucune de ces valeurs n’est une mesure sur le client.

| Classe | Cas à une cible | Écart absolu moyen | Objectif de travail | Cas à plusieurs cibles | Écart absolu moyen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Voleur | {len(rows)} | {fr(mean(abs(delta(x)) for x in rows))} % | 0,30 % | {sum(x['token']=='ROGUE' and x['targets']>1 for x in multi)} | {fr(mean(abs(x['error']) for x in multi if x['token']=='ROGUE' and x['targets']>1))} % |
| Chasseur | {sum(x['token']=='HUNTER' for x in mana)} | {fr(mean(abs(x['error']) for x in mana if x['token']=='HUNTER'))} % | 0,50 % | {sum(x['token']=='HUNTER' and x['targets']>1 for x in multi)} | {fr(mean(abs(x['error']) for x in multi if x['token']=='HUNTER' and x['targets']>1))} % |
| Paladin | {sum(x['token']=='PALADIN' for x in mana)} | {fr(mean(abs(x['error']) for x in mana if x['token']=='PALADIN'))} % | 0,50 % | {sum(x['token']=='PALADIN' and x['targets']>1 for x in multi)} | {fr(mean(abs(x['error']) for x in multi if x['token']=='PALADIN' and x['targets']>1))} % |
| Mage | {len(spells[''])} | {fr(gap(spells['']))} % | 0,50 % | {sum(x['targets']>1 for x in spells['multi_'])} | {fr(gap([x for x in spells['multi_'] if x['targets']>1]))} % |
| Guerrier | {sum(x['token']=='WARRIOR' for x in mana)} | {fr(mean(abs(x['error']) for x in mana if x['token']=='WARRIOR'))} % | 0,50 % | {sum(x['token']=='WARRIOR' and x['targets']>1 for x in multi)} | {fr(mean(abs(x['error']) for x in multi if x['token']=='WARRIOR' and x['targets']>1))} % |

{verdict} Une moyenne ne garantit pas un verdict : les cas défavorables ci-dessous, les écarts entre pièces et les combats à plusieurs cibles comptent autant.

### Cas défavorables à une cible

| Rotation | Équipement | Durée | Buffs | Écart |
| --- | --- | ---: | --- | ---: |
{worst}

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
{worst_swaps}

L’Esprit des classes à mana tient compte du bonus racial humain de 10 % et de la Marque du fauve (114 au lieu de 86 avec les améliorations de raid). Quand le personnage manque de mana, il réévalue ses priorités après un temps de réaction et dès qu’une recharge se termine. Le Chasseur récupère de la mana à l’impact de la Morsure de serpent et relance sa Marque. Le Paladin Horion renouvelle son sceau dès qu’il reste 10 secondes si le reste est en recharge. Il déclenche Faveur divine dès que l’Horion sacré est prêt.

Pendant les 1,5 seconde qui séparent le Sceau du croisé du début du combat, le Paladin régénère 13 points de mana. Dans le profil Horion, cette différence suffisait à déplacer le résultat de 4 %. Le neuvième Horion de la référence part avec 1,3 point de marge. Avec 20 points de mana en plus ou en moins au départ, la répartition des Jugements et des Horions change et le modèle passe de 556 à 591 DPS. Vérifier les écarts sur plusieurs durées quand la mana vient à manquer.

### Durée variable

Les mêmes {len(varied)} cas avec une durée tirée à ± 5 secondes, réglage par défaut de l’addon, autant de combats (`tests/varied_check.py`).

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les variations de DPS | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
{varied_text}

Voleur, coups sans dégâts propres : la pose d’un Garrot, d’une Rupture ou d’une Exposition d’armure laisse rouler le poison et les effets de l’arme, pas ceux des autres objets ; la Marque de mort porte l’attribut Suppress Weapon Procs et seul le Totem Furie-des-vents peut la suivre. Comptés sur douze combats de référence : aucun poison ni effet d’objet après 151 Marques de mort, aucun Fouet de flammes après 133 poses de Garrot ou de Rupture. Les effets périodiques d’objets (saignements, poisons, brûlures) peuvent être critiques à chaque tick, pour les trois classes. L’écart moyen des 28 profils du Voleur est de {fr(mean(map(abs,changes)))} %.

Portés depuis la référence dans cette version, sans constante d’ajustement :

- **Chasseur hybride.** Le va-et-vient entre le point de tir et le corps à corps est simulé tel que la rotation de référence le joue : marches à la vitesse de course (enchantement des bottes compris), regard toutes les 150 à 350 ms, sorts mis en file 400 ms avant d’être prêts, Tir automatique relancé une vitesse d’arme après le coup de mêlée.
- **Chasseur mêlée.** Marche d’approche entre deux tirs, sortie sous Coup de trotteur pour reposer la Morsure de serpent, Salve d’ouverture dès cinq cibles. Tir rapide accélère aussi les coups de mêlée.
- **Chasseur, tous styles.** Le tir suivant est chronométré avant les hâtes que déclenche le tir en cours ; le familier attaque dès son arrivée (0,1 à 0,9 s) ; les ticks des pièges peuvent être critiques.
- **Paladin.** Sceau de piété à sa valeur de niveau 60, effets « chance au toucher » de l’arme sur ses coups, file d’attente des sorts, sceaux et Échos lus avec un temps de réaction, dernier tick de Consécration conservé.
- **Don d’Arthas.** Le bonus de 8 dégâts physiques s’applique aux coups directs après les multiplicateurs de l’attaquant, avant les critiques, les éraflures et l’armure. Le test couvre aussi les attaques du familier et exclut le bonus sur les dégâts périodiques et magiques.
- **Familiers.** Les tests vérifient le Souffle de lave, le bonus physique des familles, la première attaque, la Frénésie et les poisons.
- **Vindicte.** Le Jugement d’autorité peut rater mais ne peut pas être esquivé. Les valeurs sont calculées au niveau 60. Marteau de courroux utilise un temps de recharge global de 1 seconde.

Limites à surveiller

- Le Chasseur attend l’armement du Piège d’immolation et exclut les tirs qui arrivent après la fin du combat. La distance de tir reste estimée et pèse davantage sur les combats courts.
- La part du familier peut s’écarter davantage que le total. Voir les 19 familles ci-dessous et vérifier les faucons séparément.
- Chez le Paladin, vérifier les profils sans améliorations de raid et le manque de mana en fin de combat.
- Le Guerrier ne reçoit aucun coup : ni rage des dégâts subis, ni talents qui en dépendent. Ses règles, ses écarts et ses limites sont dans [GUERRIER.md](docs/GUERRIER.md).

## Combats à plusieurs cibles

Profils pré-raid avec buffs, 180 secondes, 1 à 8 cibles identiques présentes pendant tout le combat (1 à 4 pour le Voleur, durée 180 ± 5 s). Le gain est l’écart avec le cas à une cible du même moteur. Le moteur de référence n’a ni renforts temporaires ni pause : ces deux réglages de DeltaSim sont couverts par des tests de cohérence, sans comparaison chiffrée.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur le gain |
| --- | ---: | ---: | ---: | ---: |
{multi_summary}

| Profil | Cibles | DPS DeltaSim | DPS WoWSims | Écart | Gain DeltaSim | Gain WoWSims |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{multi_rows}

Mécaniques alignées sur la référence dans cette version : le Déluge de lames recopie aussi la frappe du Totem Furie-des-vents, que la Marque de mort continue d’ignorer ; le Piment souffle-de-dragon touche chaque cible ; le Chasseur en mêlée pose le Piège explosif dès deux cibles et canalise Salve dès cinq ; la frappe de Furie-des-vents du Chasseur est une attaque spéciale sans érafle ; Tranchant du prédateur n’augmente plus les critiques des coups blancs ; Discipline du survivant réduit la recharge des pièges et non leur coût ; la Consécration du Paladin Vindicte garde sa place dans la rotation quel que soit le nombre de cibles. Dans cette version, le Chasseur en mêlée pose aussi la Morsure de serpent sur trois cibles en approchant et ouvre par Salve dès cinq cibles, et la Consécration du Paladin Horion rejoint la référence (elle était 16 % au-dessus par lancer). La seconde Salve dépend de la mana restante après le deuxième Piège explosif. Sa fréquence, la durée de canalisation et les techniques de zone des familiers restent approximatives.

## Tenue, Combat et Bilan

`tests/scenarios.py` exécute trois scénarios par classe dans le client simulé, sur les fichiers de l’archive. **Tenue** : chaque fiche construite par la recherche est contrôlée contre l’inventaire physique (exemplaires, objets uniques, mains, enchantement du slot porté), le parcours exhaustif est recompté indépendamment et les paires d’armes sont essayées ensemble. **Combat** : une cible, des renforts absents ou une pause vide redonnent le résultat monocible à l’identique ; limites par technique, fenêtres de renforts, pause et bornes de saisie. **Bilan** : l’imitation de `C_DamageMeter` suit la documentation Blizzard, ses valeurs protégées échouent à la moindre utilisation ; aucune lecture en combat, aucune donnée d’un autre joueur conservée, un combat illisible est signalé au lieu d’être remplacé par le précédent. Un balayage statique vérifie l’absence d’appel pour équiper, acheter, lancer un jet, écrire dans le chat ou lire le journal de combat. Ces contrôles ne remplacent pas un essai sur le client.

## Chasseur, Paladin et Guerrier

Comparaison hors jeu avec les moteurs [Chasseur]({ref}/sim/hunter), [Paladin]({ref}/sim/paladin) et [Guerrier]({ref}/sim/warrior) et les rotations de leurs spécialisations DPS à la révision `{rev}`. DeltaSim joue 1 000 combats par configuration, WoWSims autant, et 5 000 pour le Guerrier. Le personnage est humain, de niveau 60, face à une cible générique de niveau 63 avec 3 731 d’armure. Les affaiblissements sont activés, sans consommables. Les cas de 45 ou 180 secondes ont une durée fixe.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les variations de DPS |
| --- | ---: | ---: | ---: | ---: |
{mana_text}

Les caractéristiques calculées avant combat ont été vérifiées pour les {len(mana)} cas. Sur cet échantillon, l’écart absolu moyen de DPS est de **{fr(mean(abs(x['error']) for x in mana))} %**. Ces comparaisons servent au développement et ne garantissent pas la précision pour une autre combinaison. Elles ne constituent pas une mesure en jeu. Les déplacements du Chasseur hybride, le choix des rangs à faible mana, les familiers et le calendrier des sceaux restent approximatifs. Les effets spéciaux et ensembles ne sont pas tous couverts.

### Écart lors d’un changement de pièce

Chaque variante reprend la configuration pré-raid avec buffs sur 180 secondes. Une seule pièce change et les remplacements conservent le même enchantement. La dernière colonne donne la différence entre les deux variations. Les deux moteurs donnent le même sens de variation dans **{sum(x['delta']*x['reference']>0 for x in swaps)} cas sur {len(swaps)}**. Une petite différence mérite une vérification, même si les deux DPS totaux sont proches.

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
{loot_rows}

### Résultats des combats

| Rotation | Équipement | Durée | Buffs | DPS DeltaSim | DPS WoWSims | Écart |
| --- | --- | ---: | --- | ---: | ---: | ---: |
{mana_rows}

### Dégâts du familier

Le modèle Maîtrise des bêtes pré-raid combat 180 secondes avec les buffs de raid. Chaque famille est comparée sur 500 combats par moteur. Les deux colonnes de DPS mesurent uniquement le familier permanent, sans les faucons. L’écart absolu moyen sur cette contribution est de {fr(mean(abs(x['petError']) for x in pets))} %. L’écart sur le total inclut le Chasseur, le familier et les faucons.

| Famille | DPS du familier DeltaSim | DPS du familier WoWSims | Écart du familier | Écart du total |
| --- | ---: | ---: | ---: | ---: |
{pet_rows}

Le client Lua simulé contrôle aussi la reprise des sauvegardes en points, l’import des talents, les cinq pages et les cinq salles de l’Atelier, les tenues gardées, les sacs, les infobulles et les pièces suivies. Les tests EP vérifient séparément les poids fixes et les règles d’équipement.

## Mage

Comparaison hors jeu avec le [moteur du Mage]({ref}/sim/mage) et ses listes de priorités d’origine à la même révision : six spécialisations, tenue pré-raid et tenue de raid, seul, en raid ou avec tous les consommables, six peuples, 45, 180 et 300 secondes. WoWSims joue 4 000 combats par cas, DeltaSim 1 000. Les changements de pièce remplacent une ou plusieurs pièces de la tenue pré-raid : bijoux, bâtons, enchantements et ensembles. Les deux bijoux d’un même temps de recharge partent ici dans l’ordre de leurs emplacements, comme dans WoWSims ; l’addon choisit le meilleur ordre. Détail des règles et des limites dans [docs/MAGE.md](docs/MAGE.md).

| Spécialisation | Une cible, écart moyen | Maximum | Changement de pièce, erreur moyenne | Maximum | Deux à huit cibles | Durée variable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{mage_text}

## Comparaisons de DPS du Voleur

Sur les 28 configurations testées, l’écart absolu moyen entre les DPS est de **{fr(mean(map(abs,changes)))} %** et le maximum de **{fr(max(map(abs,changes)))} %**. L’écart signé moyen de {fr(mean(changes),True)} % indique que DeltaSim tend à sous-estimer les DPS sur cet échantillon. Le pourcentage prend le résultat de WoWSims comme dénominateur.

Les 11 caractéristiques vérifiées sur chaque configuration concordent à 0,00001 près. Il s’agit de la force, de l’agilité, de la puissance d’attaque, du toucher et du critique pour les attaques et les sorts, de l’expertise, du multiplicateur de hâte, de la pénétration d’armure et du bonus fixe aux dégâts physiques. Le critique tient compte du type d’arme en main droite.

## Résultats

Chaque moteur a simulé 1 000 combats indépendants par case de DPS. Chaque cas a sa propre graine, tirée de son nom : deux profils joués avec une même graine partagent leur chance, et une seule graine ferait bouger tous les écarts ensemble (docs/MOTEUR.md). Les générateurs des deux moteurs diffèrent. Les deux colonnes « Écart » donnent DeltaSim par rapport à WoWSims.

| Profil | WoWSims sans raid | DeltaSim sans raid | Écart | WoWSims raid | DeltaSim raid | Écart |
|---|---:|---:|---:|---:|---:|---:|
"""
for x,y in zip(rows[:14],rows[14:]):
    assert x['name']==y['name'] and not x['raid'] and y['raid']
    note+=f"| {x['name']} | {fr(x['wow'])} | {fr(x['dps'])} | {fr(delta(x),True)} % | {fr(y['wow'])} | {fr(y['dps'])} | {fr(delta(y),True)} % |\n"
note+=f"""
## Conditions et portée

- Voleur humain niveau 60, une cible niveau 63 de dos, 3 731 d’armure, durée 180 ± 5 secondes. Dans les deux séries, la cible subit Fracasser armure, Malédiction de témérité, Malédiction des éléments et Don d’Arthas. Les deux armes portent Poison instantané VI et Poison mortel IV, répartis selon le profil.
- La série « raid » ajoute les améliorations, consommables et deux pierres à aiguiser du scénario de référence. Elle correspond au bouton **Appliquer le raid** sans surcharge de poison. La série « sans raid » conserve les poisons et les affaiblissements de cible. Pour la reproduire, clique sur **Tout retirer** puis remets les deux poisons.
- Les douze premiers profils suivent les [ensembles de référence du simulateur]({ref}/ui/specs/rogue/dps/presets.ts). Les deux variantes Death Mark + SnD associent les talents avec Débiter aux équipements Hemorrhage disponibles. Ces deux configurations supplémentaires ont été exécutées dans les deux moteurs.
- Les résultats de référence viennent du [moteur Go]({ref}/sim/rogue) avec sa base intégrée et sa [rotation par défaut]({ref}/ui/specs/rogue/dps/apls/default.apl.json). La comparaison a utilisé Lua 5.1 hors jeu. Le seuil de 2 % sert au test de régression de ces profils. Il ne garantit aucune précision sur un autre équipement ou sur un combat réel.
- L’intervalle à 95 % affiché dans l’addon décrit le bruit d’échantillonnage de toutes les lectures d’un même résultat (docs/MOTEUR.md). Il ne couvre ni les mécaniques absentes ni les différences de modèle. Pour deux configurations identiques, les mêmes graines donnent un écart nul. De petits gains peuvent rester plus faibles que les erreurs de modèle, même avec de nombreuses itérations.

## Couverture technique

Le test de catalogue construit des profils et lance des combats courts pour les objets et les enchantements. Il vérifie aussi la résolution de 17 601 associations d’objet et de suffixe. Les tests parcourent 54 talents, neuf races, huit types de créature et les entrées de buffs et consommables. Ce contrôle vérifie le fonctionnement du code. Les 28 comparaisons ci-dessus portent uniquement sur les profils du tableau.

Les 391 avertissements de la version 0.3.0 sont détaillés dans [EFFETS.csv](EFFETS.csv).

| État de l’effet | Objets | Enchantements |
|---|---:|---:|
| Modélisé avec les paramètres intégrés | {counts['Modélisé','Objet']} | {counts['Modélisé','Enchantement']} |
| Modélisé après saisie d’une fréquence | {counts['Fréquence à renseigner','Objet']} | {counts['Fréquence à renseigner','Enchantement']} |
| Dégâts de l’invocation à mesurer | {counts['Dégâts à mesurer','Objet']} | {counts['Dégâts à mesurer','Enchantement']} |
| Sans apport retenu dans la rotation étudiée | {counts['Hors rotation','Objet']} | {counts['Hors rotation','Enchantement']} |
| Non simulé | {counts['Non simulé','Objet']} | {counts['Non simulé','Enchantement']} |

**{sum(x[0]=='Objet' for x in partial)} objets et {sum(x[0]=='Enchantement' for x in partial)} enchantement** déclenchent encore un avertissement. [Effets-a-verifier.csv](Effets-a-verifier.csv) en donne la liste. Une fréquence ou une mesure manquante vaut zéro tant que l’utilisateur ne la renseigne pas. Les statistiques permanentes reconnues restent incluses. La catégorie hors rotation regroupe notamment soins, défense, contrôle et effets à distance.

Les tests en Lua couvrent les effets déclarés. Quatorze cas supplémentaires comparent les dégâts des objets à ceux du Voleur de référence dans WoWSims. Ils contrôlent notamment le toucher en main gauche, un gardien, les fréquences manuelles et la condition de cible mécanique. Les gardiens, les déclenchements par sort et les dégâts périodiques restent des estimations. Les 28 références du tableau ne mesurent pas la précision individuelle des nouveaux effets.

## Disponibilité du contenu en 0.11.1

Le filtre utilise la [phase active]({ref}/ui/sim/constants/other.ts) et la [classification des objets et enchantements]({ref}/proto/ui.proto) de la même révision que le catalogue. À la publication de la 0.11.1, la phase 1 regroupait 3 809 objets et 173 enchantements. La valeur 2 indiquait une phase inconnue pour 323 objets et 31 enchantements. Le sélecteur permet de les inclure explicitement.

Les tests hors jeu contrôlent la liste des instances, la recherche d’un objet de Naxxramas, le filtrage des enchantements, la conservation des favoris et le retour au réglage par défaut. Une deuxième session Lua recharge le choix du personnage sauvegardé.

## Journal et mises à jour en 0.11.0

Le catalogue a été régénéré depuis [WoWSims Forever, révision {rev[:8]}]({ref}). Cette version comprend 4 132 objets, 204 sorts d’application distincts et 3 076 objets de provenance connue. Le contrôle vérifie les 112 fréquences de déclenchement comparables par identifiant de pièce et de sort. Il vérifie la correspondance des données, sans garantir le comportement de chaque effet en combat. Les prix de 164 recettes ou produits peuvent être estimés si Auctionator possède une cotation complète.

Le test de Crusader vérifie que le survol et l’icône utilisent le sort d’application 20034. Le déclenchement Holy Strength 20007 reste un effet de combat. Les enchantements de gants et d’arme donnant 15 Agilité partagent l’effet 2564. Ils utilisent désormais leurs recettes respectives 25080 et 23800. La révision fournit aussi les fréquences de Riftbite et Excavator’s Brand. La cible générique n’incante pas, ce qui exclut le multiplicateur conditionnel de Riftbite.

Le journal est testé avec des changements de filtre, la recherche d’Onyxia, les phases, les écrans de prix et d’infobulles, puis un aller-retour entre le classement et une instance. Les sept modèles sont évalués sur la même fiche quand leurs armes le permettent. Le DPS d’une variante retenue est vérifié avec une simulation directe avant toute utilisation en jeu.

## Guide d’équipement et combats courts en 0.10.0

Le moteur attend la fin de la récupération globale pour le thé de chardon. La priorité de Poussée d’adrénaline sous Débiter reste applicable quand la technique raciale de camouflage est absente. Les douze tests supplémentaires comparent le DPS total, avec 1 000 combats par moteur et par cas. L’écart absolu moyen est de **{fr(mean(abs(q['pct']) for q in plan))} %**, le maximum de **{fr(max(abs(q['pct']) for q in plan))} %**. Ces écarts portent sur les personnages complets. Ils ne mesurent pas isolément la précision de chaque déclenchement ou du gain entre deux pièces.

| Configuration | DeltaSim | WoWSims | Écart |
|---|---:|---:|---:|
{plan_rows}

Les tests Lua vérifient les deux remplacements simultanés et les résultats individuels après permutation des objets dans le sac, l’enchantement porté, les filtres par source, le classement par instance, la lecture de la banque ouverte et une comparaison directe à 1 000 combats. Ils contrôlent aussi les prix absents, le survol avec Maj, les favoris, le changement de cible, les jets de groupe et l’interruption en combat.

Le test de persistance sérialise les données de sauvegarde et recharge le manifeste dans deux autres machines Lua. À conditions égales, la comparaison automatique et le guide ne relancent aucun combat pour la pièce testée. Une armure différente invalide les deux résultats.

Les événements du client, les infobulles, la banque et les prix d’Auctionator sont simulés dans les tests. Les aperçus utilisent des icônes de démonstration. La compatibilité avec les interfaces personnalisées et les temps réels dans WoW restent à contrôler en jeu.

## Capes à suffixe et épaules en 0.9.1

Le test reprend le modèle Combat SS pré-raid avec buffs de raid, Wyrmhide Spaulders sans enchantement et Serpentskin Cloak enchantée +3 Agilité. Chacun des deux moteurs simule 5 000 combats par configuration. Une seule pièce change à la fois. Les valeurs sont des variations moyennes de DPS pour ce modèle. Elles ne prédisent pas le résultat exact du personnage des captures.

| Remplacement | Cible | DeltaSim | WoWSims Forever |
|---|---|---:|---:|
{capture_rows}

Le remplacement des épaules retire 1,5 point de toucher et 12 PA, ou 30 PA face à un draconien. Il apporte 4 Agilité et 15 Intelligence avant buffs. Pour les capes, le bonus 12733 apporte 26 PA et les deux pièces gardent +3 Agilité. Les cinq configurations concordent sur la PA effective, l’agilité et les deux valeurs de toucher. Le test Go inclut dans la PA effective les bonus spécifiques à la cible.

Les liens reconstitués couvrent les bonus Forever, les anciens suffixes, les liens tronqués, les bonus contradictoires, les sacs et les jets. L’audit teste la lecture des 17 601 couples du catalogue à partir de liens à plusieurs bonus. Le test de survol prolonge une série imprécise de 60 à 200 combats et vérifie la réutilisation des tirages en mémoire. La marge statistique reste approximative. Elle ne tient pas compte des limites du modèle.

## Ensembles et enchantements en 0.9.0

Sur le profil Combat SS pré-raid, chaque moteur a simulé 1 000 combats pour chacun des six équipements. Le toucher et la puissance d’attaque sont identiques dans les deux moteurs. Les colonnes de déclenchements indiquent le nombre moyen de regains d’énergie de Darkmantle par combat.

| Pièces équipées | Toucher | PA | Regains DeltaSim | Regains WoWSims | DPS DeltaSim | DPS WoWSims |
|---|---:|---:|---:|---:|---:|---:|
{set_rows}

Les [gants et jambières Devilsaur](https://www.wowhead.com/forever/item=15063/devilsaur-gauntlets) donnent ensemble 2 % de toucher. Le [bonus de Darkmantle](https://github.com/wowsims/forever/blob/{rev}/sim/common/forever/items_sets.go#L530-L581) peut rendre 20 points d’énergie dès quatre pièces, y compris sur une attaque réussie du Totem Furie-des-vents. Le bonus de 40 PA s’ajoute à six pièces. Le test Lua ajoute et retire les pièces une par une. Les totaux de PA du tableau dépendent également des statistiques propres aux pièces remplacées.

Les autres tests vérifient le déclenchement simultané de la perte d’un bonus et du gain d’un autre, les conditions de cible humanoïde, les coûts en énergie, le maintien de l’enchantement de chaque emplacement et l’absence de résultat trompeur quand l’enchantement porté est illisible. Ces tests ne garantissent pas la prise en charge exhaustive de tous les ensembles du jeu.

## Chained Essence of Eranikus en 0.8.2

L’objet 10455 déclenche le nuage 12766. Le [modèle de WoWSims Forever]({ref}/sim/common/forever/items_trinkets.go#L408-L444) et ses [tests du bijou]({ref}/sim/common/forever/items_trinkets_test.go#L365-L464) retiennent neuf pulsations du sort 1300240, de la seconde 2 à la seconde 18. Chaque pulsation vérifie le toucher des sorts et inflige 140 dégâts de Nature avant les modificateurs, doublés si la cible est un Troll. Le critique de base du voleur est nul pour ce sort. Le nuage ne bénéficie ni de sa puissance des sorts ni du critique de son équipement.

Les deux moteurs ont exécuté 1 000 combats de 180 secondes par cible, avec le profil Combat SS pré-raid en conditions de raid et le bijou dans le premier emplacement. Ce tableau isole le DPS du nuage sur une seule cible de niveau 63 présente pendant toute la durée de l’effet.

| Cible | DeltaSim | WoWSims |
|---|---:|---:|
| Humanoïde | {fr(eras[0][0])} | {fr(eras[0][1])} |
| Troll | {fr(eras[1][0])} | {fr(eras[1][1])} |

Le test Lua vérifie également les deux emplacements, les combats courts, les ratés, le délai partagé des bijoux et la réutilisation après 600 secondes. Si une rotation personnalisée ne prévoit ni Débiter ni Marque de mort, DeltaSim suppose que le bijou est utilisé dès sa disponibilité. Le simulateur reste monocible et suppose le bijou disponible au début de chaque combat.

## Couleurs des écarts en 0.8.1

Le test hors jeu compare deux emplacements d’une même arme. Un gain de 3,5 DPS avec une marge de 5,0 reste vert et porte un point d’interrogation dans l’infobulle. Une baisse de 8,0 DPS avec une marge de 2,0 apparaît en rouge. Le test vérifie aussi les valeurs nulles et les estimations, le détail du butin, la fenêtre de jet et la variation sur les onglets Personnage et Dégâts.

## Comparaison automatique en 0.8.0

Le mode auto utilise les mêmes profils, tirages et écarts appariés que **Sacs & butin**. Le calcul porte sur 60 combats par configuration avec une première estimation à 12. Il vise 2 ms de simulation par image en arrière-plan. Pour un survol, il utilise le budget de la fiche dans la limite de 5 ms. Ces budgets ne constituent pas une garantie de durée. Une simulation manuelle ou un jet de groupe peut interrompre le travail de fond. La file reprend hors combat.

Les tests hors jeu démarrent le mode auto sur un client simulé sans ouvrir DeltaSim. Ils vérifient les sacs, les onglets de banque personnels et de compte, le retrait de ces onglets après fermeture et le calcul des liens reçus. Ils contrôlent les doublons, les enchantements et suffixes, l’invalidation après changement de cible ou de pièce portée et la conservation des résultats après une modification d’équipement limitée au simulateur.

Le test d’infobulle contrôle l’affichage du calcul en cours puis de la marge à 95 %, les deux emplacements d’une arme et le déplacement du curseur vers un autre objet. Il vérifie la conservation des lignes du client et des autres addons. Il ne valide pas le rendu exact, les performances en jeu ni chaque gestionnaire de sacs tiers. Les chiffres ci-dessus sur 1 000 combats et ci-dessous sur 2 000 combats concernent le modèle de calcul. La marge sur 60 combats est généralement plus grande.

## Infobulles de comparaison en 0.7.1

Le test reproduit le parcours **Sacs & butin → Essayer → Personnage → survol** avec la comparaison automatique du client simulée. La version 0.7.0 pouvait repositionner la première infobulle du jeu sur la seconde. La 0.7.1 utilise deux infobulles WoW réservées à DeltaSim pour la pièce simulée et la pièce portée à l’emplacement choisi. Les cadres de comparaison du jeu restent sous le contrôle du client.

Le test couvre les deux mains, le deuxième anneau et le premier bijou à quatre positions ou largeurs d’écran. Il vérifie aussi la fermeture des infobulles lors du changement de page et l’arrivée tardive des données d’objet. Les mesures de placement utilisent des cadres simulés hors jeu. Le rendu avec les autres addons reste à vérifier dans WoW. Le moteur de calcul et les données de la 0.7.0 sont inchangés.

## Comparaison des sacs et du butin en 0.7.0

Pour contrôler les écarts de DPS indiqués pendant un jet, les deux moteurs ont simulé un Voleur humain Combat SS pré-raid en conditions de raid. La puissance des deux armes et les bonus d’ensemble sont recalculés pour chaque remplacement. Chacune des sept lignes a été jouée **2 000 fois dans chaque moteur**, avec la graine 12345. Ce test supplémentaire porte sur du matériel de démonstration. Les 28 références en tête de rapport restent calculées séparément.

| Configuration | DPS WoWSims | DPS DeltaSim | Gain WoWSims | Gain DeltaSim et marge à 95 % |
|---|---:|---:|---:|---:|
{sample_rows}

Les deux essais de Deathbringer sans enchantement sont désormais des témoins manuels. Les comparaisons de butin conservent automatiquement Croisé pour cet équipement. Pour Deathbringer (17068) sans enchantement, les deux moteurs trouvent un gain en main droite et une perte en main gauche. Après reprise de Croisé (1900) en main gauche, WoWSims trouve {fr(loot[4]['go_delta'],True)} DPS et DeltaSim {fr(loot[4]['delta'],True)} ± {fr(loot[4]['margin'])} DPS. Le signe du gain est sensible à l’échantillon. Le contrôle complémentaire de 8 000 combats est reproductible avec `python tests/loot_reference.py --offhand`. Pour Band of Fallen Ambition (280212), les deux moteurs préfèrent remplacer le deuxième anneau. L’écart maximal entre les gains moyens des deux moteurs est de **{fr(max(abs(e["delta"]-e["go_delta"]) for e in loot))} DPS** sur ces cas.

Le point de départ utilise les pièces portées et la préparation de la fiche. Chaque variante change un seul emplacement. Le calcul associe chaque combat à son équivalent avec la même graine et estime l’incertitude de la différence. La marge tient pour l’ensemble des lectures d’un résultat, de 12 à 1 000 combats, et pour le choix entre deux emplacements valides (docs/MOTEUR.md). Elles ne couvrent pas les erreurs de modélisation.

Les tests hors jeu contrôlent la lecture des sacs, les enchantements et suffixes des liens, les deux emplacements, les pièces uniques, les déplacements dans les sacs et les données de lien tardives. Les scénarios de jets couvrent la file d’attente, le décompte, la fermeture, l’expiration, la désactivation de la fenêtre, l’entrée et la sortie de combat. Le test de prolongation de 60 à 200 combats par configuration contrôle les résultats et le nombre d’itérations. Les boutons de jet et d’équipement du jeu restent indépendants. Les tests utilisent une imitation des événements du client Forever. La vérification visuelle et le chronométrage en jeu restent à faire.

## Icônes de la 0.6.0

Les tests vérifient les associations d’icônes des 204 enchantements, des pierres et huiles et des sources de dégâts rencontrées sur les 14 modèles. Les textures réelles et les infobulles WoW restent à contrôler dans le client.

## Correctif d’affichage 0.5.1

Le test de régression clique sur **Préparation**, **Tout retirer**, puis **Personnage**. Il vérifie les deux chemins de retour, les 16 combinaisons de poisons et de pierres des deux mains, un calcul sans préparation et la reprise de la navigation après une erreur d’affichage provoquée. Ce correctif ne modifiait pas le moteur de calcul.

## Fiche unique en 0.5.0

Sur le banc de test Lua 5.1, le personnage importé est un Voleur Combat et le modèle chargé est Mutilate BiS en raid. La 0.4.0 simule les deux. La 0.5.0 calcule uniquement la fiche affichée. La valeur de cette fiche est identique à 0,0000001 de DPS près dans les deux versions. Le nombre de combats passe de {prev['calls']} à {now['calls']} et le temps de calcul de {fr(prev['seconds'])} s à {fr(now['seconds'])} s. Les appels à la mise à jour avant la première estimation passent de {prev['first']} à {now['first']}. La durée réelle dans WoW dépend du client et du matériel.

Les tests du client simulé vérifient la reprise des sauvegardes 0.4, la modification de la fiche, le suivi des emplacements, les 14 préparations de raid, le retour au personnage, les infobulles différées, la rotation et le zoom du modèle, l’annulation du calcul, le cache et le DPS après une modification. Les aperçus utilisent une illustration originale et des icônes de démonstration. La validation visuelle 3D dans le client WoW reste à faire.

## Historique des performances de la 0.4.0

Le test compare les versions 0.3.0 et 0.4.0 en Lua 5.1 sur le même poste, à graines identiques. Les 1 400 combats du test principal et les 928 essais complémentaires conservent les mêmes DPS à 0,0000001 près pour les configurations communes. Le moteur évite de réévaluer les priorités quand aucune action ne peut encore se déclencher.

| Mesure hors jeu | 0.3.0 | 0.4.0 |
|---|---:|---:|
| Moteur seul, 50 combats sur chacune des 28 configurations | {fr(a)} s | {fr(b)} s |
| Première comparaison de 2 × 200 combats | {fr(old['seconds'])} s | {fr(new['seconds'])} s |
| Comparaison après un changement d’enchantement | {fr(old['edit_seconds'])} s | {fr(new['edit_seconds'])} s |
| Premier affichage, en appels à la mise à jour de l’interface | {old['first']} | {new['first']} |
| Résultat final, en appels à la mise à jour | {old['frames']} | {new['frames']} |
| Même calcul relancé à l’identique, en appels à la mise à jour | {old['warm']} | {new['warm']} |

Le moteur seul est **{fr(a/b)} fois plus rapide** sur ce test. Après un changement d’enchantement sur l’essai, la réutilisation du calcul de référence porte ce facteur à **{fr(old['edit_seconds']/new['edit_seconds'])}**. Les durées incluent le temps d’exécution dans le banc de test, sans attente entre les images. Les mises à jour sont simulées avec un budget de 5 ms. Le premier affichage de la 0.4.0 est une estimation sur 20 combats. La 0.3.0 attendait le résultat final. La vitesse réelle dépend du client, du matériel et de la fréquence d’affichage.

"""
# Same bytes on every platform: the repository keeps CRLF and the archive is compared byte for byte.
Path('VALIDATION.md').write_bytes(note.replace('\r\n','\n').replace('\n','\r\n').encode('utf8'))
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

