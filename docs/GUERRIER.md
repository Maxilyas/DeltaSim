# Le Guerrier qui fait des dégâts

Au niveau 60, DeltaSim simule les combats du Guerrier Fureur, à deux armes ou à une arme à deux mains, et du Guerrier Armes. Le Guerrier Protection garde ses statistiques et ses points, comme tout Guerrier avant le niveau 60 ([les neuf classes](CLASSES.md)).

Toutes les règles viennent de la révision de [WoWSims Forever](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/warrior) dont se sert le reste de l’addon. Aucun nombre n’a été ajusté pour rapprocher un résultat.

## Écarts mesurés

Un cas est un personnage complet, sa préparation et son combat. Chaque référence compte 5 000 combats, 4 000 pour la dernière ligne ; DeltaSim en joue 1 500 à 5 000. Le hasard seul explique 0,1 à 0,2 % d’écart.

| | Cas | Écart moyen | Pire cas | Écart sur ce que rapporte le changement |
| --- | ---: | ---: | ---: | ---: |
| Une cible : tenues, durées, avec et sans raid, une pièce changée | 46 | 0,14 % | 1,00 % | 0,7 DPS |
| Durée tirée à ± 5 s | 46 | 0,16 % | 0,65 % | 0,8 DPS |
| Deux à huit cibles | 18 | 0,12 % | 0,34 % | 2,1 DPS |
| Habitudes de jeu, races, consommables | 62 | 0,11 % | 0,27 % | 0,8 DPS |
| Armes, bijoux et ensembles, avec leur combat entier | 28 | 0,11 % | 0,23 % | 1,4 DPS |
| Talents, un par un | 90 | 0,09 % | 0,32 % | 0,6 DPS |
| Chaque pièce qui a un effet, une par une | 218 | 0,11 % | 1,09 % | 2,1 DPS |

Chaque changement qui vaut au moins 5 DPS a le bon signe. À une cible, l’écart moyen est de 0,12 % à deux armes, 0,10 % à deux mains, 0,20 % pour Armes. Le pire cas, Armes, meilleure tenue, 45 secondes, vient du hasard : avec 30 000 combats de chaque côté, il passe de 1,00 à 0,16 %.

**Les caractéristiques** des 290 personnages de référence sont justes au dernier chiffre, treize nombres chacun.

**Par technique**, écart moyen sur les 46 cas à une cible :

| Technique | Deux armes | Deux mains | Armes |
| --- | ---: | ---: | ---: |
| Main droite | -0,08 % | +0,11 % | -0,04 % |
| Main gauche | -0,08 % | — | — |
| Totem Furie-des-vents | -0,01 % | -0,09 % | -0,29 % |
| Sanguinaire | -0,09 % | +0,02 % | — |
| Frappe mortelle | — | — | -0,28 % |
| Tourbillon | -0,31 % | -0,01 % | — |
| Exécution | -0,27 % | +0,29 % | -0,20 % |
| Frappe héroïque | -0,10 % | +0,82 % | +0,21 % |
| Fulgurance | +0,01 % | -0,20 % | -0,33 % |
| Blessures profondes | +0,02 % | +0,37 % | -0,26 % |
| Pourfendre | -0,05 % | -0,16 % | +0,07 % |
| Heurtoir | — | — | -0,28 % |
| Frappe perforante | -0,19 % | — | -0,12 % |
| Brise-genou | -0,35 % | +0,18 % | -0,27 % |
| Maître d’armes, épées | — | — | -0,78 % |

## Ce qui est simulé

**La rage.** Un coup blanc qui touche en donne 3,46 par seconde de vitesse d’arme, 4,5 avec une arme à deux mains, le double sur un critique, la moitié en main gauche. Les coups du Totem Furie-des-vents et les coups supplémentaires comptent comme des coups de la main droite. Frappe héroïque et Enchaînement remplacent le coup et n’en donnent pas. Une technique ratée ou esquivée rend 80 % de son coût, sauf Exécution, Enchaînement et Tourbillon.

**Les postures.** Changer garde 10 points de rage, 5 de plus par rang de Maîtrise tactique améliorée, et la suivante attend une seconde. Fureur passe en posture de combat pour Fulgurance, Pourfendre et Frappe perforante, puis revient.

**Les techniques.**

| | Rage | Recharge | Dégâts avant l’armure |
| --- | ---: | ---: | --- |
| Sanguinaire | 30 | 6 s | 48 et 45 % de la puissance d’attaque |
| Frappe mortelle | 30 | 6 s | 150 % de l’arme et de 160 |
| Tourbillon | 25 | 10 s | l’arme sur quatre cibles, la main gauche aussi ; 15 ou 30 % de plus sur la première avec le talent |
| Frappe héroïque | 15 | coup suivant | l’arme et 138, ou 157 au rang 9 |
| Enchaînement | 20 | coup suivant | l’arme et 50, deux cibles |
| Exécution | 15 | | 600 et 15 par point de rage qui reste, sous 20 % de vie |
| Fulgurance | 5 | 5 s | l’arme et 35, dans les cinq secondes qui suivent une esquive |
| Heurtoir | 15 | 15 s | l’arme et 87, après 1,5 s d’incantation |
| Frappe perforante | 0 | 15 s | 75 % de l’arme, et 15 points de rage |
| Pourfendre | 10 | | sept fois 21 et 2 % de la puissance d’attaque |
| Brise-genou | 10 | | 45 |
| Fracasser armure | 15 | | 450 points d’armure en moins, cinq fois |

S’y ajoutent Souhait mortel, Témérité, Rage berserker, Rage sanguinaire, Cri de guerre, Attaques circulaires, Reckless Swings et les capacités de race.

**Les talents.** Tous ceux qui changent les dégâts ou la rage. Chacun a été retiré ou ajouté seul, dans les trois spécialisations.

**Les pièces.** Les effets des armes, des bijoux et des ensembles, chacun joué seul contre la référence (`tests/warrior_wear_refs.json`). La table commune avait été écrite pour le Voleur : `tools/warrior_effects.py` corrige pour le Guerrier une douzaine de pièces qu’elle décrivait autrement, dont Arcanite Champion et Doombringer.

**La rotation.** Les trois listes de priorités de la référence, compilées par `tools/warrior_rotation.py`. La liste suit les talents et l’arme : passer à une arme à deux mains se juge avec la liste qui lui va. Chaque interrupteur de ces listes est une habitude de la salle Adversaire, montrée seulement quand elle change quelque chose dans ce combat :

- Fulgurance, Pourfendre et Brise-genou pour Fureur, le changement de posture et Brise-genou pour Armes ;
- Témérité, que la référence laisse de côté : elle couvre les quinze dernières secondes ;
- Fracasser armure : le poser, l’entretenir, ou le laisser à un autre ;
- les rangs appris dans les livres, Cri de guerre 7 et Frappe héroïque 9.

## Les règles qui ont compté

Chacune a été lue dans le code de la référence après un écart. À regarder en premier si un nombre surprend en jeu.

- L’amélioration que donne une arme commence 10 ms après le coup. La frappe de Furie-des-vents du même instant n’en profite pas.
- Une épée de Maître d’armes tire une fois par Enchaînement, une fois au plus par Tourbillon, jamais sur les frappes d’Attaques circulaires.
- Exécution porte d’abord un coup sans dégâts qui touche toujours, puis le vrai. La rage qui reste n’est dépensée que s’il touche.
- Sans Sanguinaire ou Frappe mortelle dans les talents, la liste ne les attend plus avant une technique plus faible (Fureur sans Sanguinaire : -8,1 % avant cette règle).
- La blessure ouverte par une arme compte comme une technique de la main droite. Cruauté l’aide, et après un coup blanc de cette main elle relance une fois les effets de l’arme. Six armes en ouvrent de plus profondes sous 25 % de vie.
- Un saignement ou un poison peut rater, et chaque nouvelle application remet ses battements à zéro. Deux saignements perdent un dixième de l’armure, trois autres l’armure entière.
- Un sort d’objet rate selon les niveaux seuls. La compétence de l’arme n’y change rien.
- Les huiles d’ombre et de givre gagnent des dégâts à chaque niveau depuis le premier.
- Don d’Arthas ajoute ses 8 dégâts après les multiplicateurs, avant l’armure.
- Rien n’est lancé pendant la course du début, ni pendant l’incantation de Heurtoir.

## Limites

- **Aucun coup reçu.** Ni rage des dégâts subis, ni Enrager, Folie sanguinaire et Gore Drinker, qui ne servent que quand on est frappé. Un Guerrier qui tient sa cible a plus de rage qu’ici.
- **La référence joue ses listes, pas un joueur.** Elle réagit en 150 à 350 ms. Une autre façon de jouer peut faire mieux ou moins bien.
- **Annoncés comme non comptés** : 38 pièces, dont Nightfall, Ravager, Blackblade of Shahram et Blade of Hanna ; le bonus de quatre pièces de Defias Leather, Chain of the Scarlet Crusade et Spirit of Eskhandar ; Bloodvine Garb et Blood Tiger Harness, qui demandent un métier. La réponse reste alors « à vérifier ».
- **Les créatures invoquées** par un bijou restent des estimations communes à toutes les classes. L’infobulle le dit.
- **Un seul explosif à la fois**, sans la charge de sapeur.
- **Effets des armes sous le niveau 40 environ.** La référence les connaît sans les jouer. DeltaSim les compte, jusqu’à 3 % de plus.
- **Bijoux à recharge partagée.** La référence suit l’ordre des emplacements, DeltaSim celui qui rapporte le plus (`UseOrder.lua`) : jusqu’à 1 % de plus.
- **Everlook Pathcarver** est compté 1,4 DPS trop haut : l’armure devrait réduire son coup.
- **Renforts et pauses** n’ont pas de référence, comme pour les autres classes.

## À mesurer en jeu

- L’identifiant des sorts d’Exécution et du Tourbillon de la main gauche dans le compteur de dégâts du client. Le Bilan les range sous ces deux techniques.
- Les noms français des techniques nouvelles, Frappe perforante et Reckless Swings. Le nom du client passe avant celui de l’addon.
- Ce que la référence marque elle-même comme non vérifié : les frappes d’Attaques circulaires en main gauche et le critique de celles qui viennent d’Exécution.
- Un combat réel de trois minutes dans le Bilan, pour chaque spécialisation.

## Vitesse

Un combat de trois minutes contre une cible demande, en milliers d’instructions Lua, 342 à deux armes, 220 à deux mains et 211 pour Armes. Le Voleur en demande 310 à 361 selon ses talents. En temps, meilleure mesure sur cinq : 2,0, 1,3 et 1,3 ms, contre 1,7 à 2,1 ms pour le Voleur.

Contre quatre cibles, Fureur à deux armes coûte un quart de plus que le Voleur : 438 contre 312 à 362, et 2,6 ms contre 1,7 à 2,1. Tourbillon y frappe huit fois. Un combat ne garde rien en mémoire.

## Les fichiers

| | |
| --- | --- |
| `Warrior.lua` | Poids, modèles, pièces, ensembles et consommables. Généré par `tools/gear_modules.py` avec `tools/warrior_effects.py` et `tests/warrior_sets.json` |
| `WarriorProfiles.lua` | Ses caractéristiques, ses habitudes et ce qui n’est pas compté. `ManaProfiles.lua` additionne les pièces avant lui |
| `WarriorRotation.lua` | Les trois listes, générées par `tools/warrior_rotation.py` |
| `WarriorCombat.lua` | Le combat. Les tables d’attaque viennent d’`Engine.lua`, les bijoux et les races d’`Extras.lua` |

## Refaire les mesures

```sh
python tests/warrior.py                        # chaque règle contre son nombre, et les 290 personnages
python tests/warrior_check.py --strict         # habitudes, ensembles, talents, puis chaque pièce
python tests/warrior_check.py refs 5000 --only=arms --case="bis raid 45" --detail
python tests/combat_check.py                   # une cible, les quatre classes
```

Les références se refont dans `.ref/forever` avec `warrior_bench` ; `tools/setup_reference.sh` donne les réglages. `RS_TRACE=1 RS_ONLY=arms RS_CASE="pre raid 180" warrior_bench Execute` écrit un combat ligne par ligne, et `RS_WEAR=12:21670` essaie une pièce.

## Ce qui reste

- Les mesures en jeu ci-dessus.
- Le moteur du Voleur et celui du Chasseur et du Paladin gardent d’anciennes règles sur des effets rares, laissées telles quelles pour ne pas bouger leurs résultats : l’amélioration dès l’instant du coup, la blessure d’une arme sans les talents d’arme, le saignement qui ne rate jamais et garde son rythme, la blessure critique qui ne double pas Don d’Arthas, les blessures sans leurs dégâts doublés sous 25 % de vie, les huiles calculées avec trop peu de niveaux, et pour le Voleur le raté des sorts qui dépend de l’arme. Dans la table commune, Barman Shanker fait deux fois plus de dégâts de dos, Demonfork et Farraki Kris ne font pas de critique, Scented Runewood Brooch ne vise que les Furbolgs.
- La rage des dégâts subis, si le Guerrier Protection reçoit un jour son combat.
