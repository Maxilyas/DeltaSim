# RogueSim 0.13.0 • Comparaisons avec WoWSims Forever

## Chasseur et Paladin

Comparaison hors jeu avec les moteurs [Chasseur](https://github.com/wowsims/forever/tree/784897e1083b0a2cb0cc1bba9c969c92bdd29cf6/sim/hunter) et [Paladin](https://github.com/wowsims/forever/tree/784897e1083b0a2cb0cc1bba9c969c92bdd29cf6/sim/paladin) et les rotations des deux spécialisations DPS de la révision `784897e1083b0a2cb0cc1bba9c969c92bdd29cf6`. Les deux moteurs utilisent chacun 1 000 combats par configuration. Le personnage est humain, de niveau 60, face à une cible générique de niveau 63 avec 3 731 d’armure. Les affaiblissements sont activés, sans consommables. Les cas de 45 ou 180 secondes ont une durée fixe.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les variations de DPS |
| --- | ---: | ---: | ---: | ---: |
| Chasseur | 35 | 1,12 % | 3,29 % | 2,58 DPS |
| Paladin | 13 | 2,37 % | 4,00 % | 5,27 DPS |

Les caractéristiques calculées avant combat ont été vérifiées pour les 48 cas. Sur cet échantillon, l’écart absolu moyen de DPS est de **1,46 %**. Ces comparaisons servent au développement et ne garantissent pas la précision pour une autre combinaison. Elles ne constituent pas une mesure en jeu. Les déplacements du Chasseur hybride, le choix des rangs à faible mana, les familiers et le calendrier des sceaux restent approximatifs. Les effets spéciaux et ensembles ne sont pas tous couverts.

### Écart lors d’un changement de pièce

Chaque variante reprend la configuration pré-raid avec buffs sur 180 secondes. Une seule pièce change et les remplacements conservent le même enchantement. La dernière colonne donne la différence entre les deux variations. Les deux moteurs donnent le même sens de variation dans **21 cas sur 21**. Une petite différence mérite une vérification, même si les deux DPS totaux sont proches.

| Rotation | Modification | Gain RogueSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
| Précision | Arme remplacée | +21,79 | +20,67 | +1,13 |
| Précision | Bijou retiré | -12,24 | -10,92 | -1,32 |
| Précision | Torse retiré | -40,24 | -26,22 | -14,03 |
| Maîtrise des bêtes | Arme remplacée | +21,01 | +21,42 | -0,41 |
| Maîtrise des bêtes | Bijou retiré | -12,46 | -10,13 | -2,33 |
| Maîtrise des bêtes | Torse retiré | -41,47 | -40,11 | -1,36 |
| Survie distance | Arme remplacée | +23,45 | +18,17 | +5,28 |
| Survie distance | Bijou retiré | -9,90 | -9,12 | -0,78 |
| Survie distance | Torse retiré | -32,41 | -32,91 | +0,50 |
| Survie mêlée | Arme remplacée | +17,11 | +15,59 | +1,52 |
| Survie mêlée | Bijou retiré | -12,77 | -15,74 | +2,97 |
| Survie mêlée | Torse retiré | -29,26 | -29,56 | +0,30 |
| Survie hybride | Arme remplacée | +10,54 | +9,60 | +0,94 |
| Survie hybride | Bijou retiré | -14,51 | -15,18 | +0,67 |
| Survie hybride | Torse retiré | -35,51 | -40,64 | +5,13 |
| Vindicte | Arme remplacée | +27,26 | +21,73 | +5,53 |
| Vindicte | Bijou retiré | -10,47 | -12,63 | +2,16 |
| Vindicte | Torse retiré | -41,31 | -28,12 | -13,19 |
| Horion sacré | Arme remplacée | +21,74 | +24,24 | -2,50 |
| Horion sacré | Bijou retiré | -8,40 | -6,23 | -2,16 |
| Horion sacré | Torse retiré | -4,65 | -10,72 | +6,07 |

### Résultats des combats

| Rotation | Équipement | Durée | Buffs | DPS RogueSim | DPS WoWSims | Écart |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Précision | Pré-raid | 180 s | Non | 523,15 | 506,51 | +3,29 % |
| Précision | Pré-raid | 180 s | Oui | 645,97 | 641,86 | +0,64 % |
| Précision | Phase 1 | 180 s | Oui | 780,62 | 786,56 | -0,76 % |
| Précision | Pré-raid | 45 s | Oui | 908,05 | 907,42 | +0,07 % |
| Précision | Arme remplacée | 180 s | Oui | 667,76 | 662,52 | +0,79 % |
| Précision | Bijou retiré | 180 s | Oui | 633,72 | 630,93 | +0,44 % |
| Précision | Torse retiré | 180 s | Oui | 605,72 | 615,64 | -1,61 % |
| Maîtrise des bêtes | Pré-raid | 180 s | Non | 581,37 | 578,04 | +0,58 % |
| Maîtrise des bêtes | Pré-raid | 180 s | Oui | 699,29 | 708,30 | -1,27 % |
| Maîtrise des bêtes | Phase 1 | 180 s | Oui | 839,75 | 847,54 | -0,92 % |
| Maîtrise des bêtes | Pré-raid | 45 s | Oui | 934,73 | 933,43 | +0,14 % |
| Maîtrise des bêtes | Arme remplacée | 180 s | Oui | 720,29 | 729,72 | -1,29 % |
| Maîtrise des bêtes | Bijou retiré | 180 s | Oui | 686,82 | 698,17 | -1,63 % |
| Maîtrise des bêtes | Torse retiré | 180 s | Oui | 657,82 | 668,19 | -1,55 % |
| Survie distance | Pré-raid | 180 s | Non | 409,42 | 404,45 | +1,23 % |
| Survie distance | Pré-raid | 180 s | Oui | 522,56 | 528,42 | -1,11 % |
| Survie distance | Phase 1 | 180 s | Oui | 654,60 | 656,23 | -0,25 % |
| Survie distance | Pré-raid | 45 s | Oui | 746,72 | 743,68 | +0,41 % |
| Survie distance | Arme remplacée | 180 s | Oui | 546,01 | 546,59 | -0,11 % |
| Survie distance | Bijou retiré | 180 s | Oui | 512,66 | 519,29 | -1,28 % |
| Survie distance | Torse retiré | 180 s | Oui | 490,15 | 495,50 | -1,08 % |
| Survie mêlée | Pré-raid | 180 s | Non | 433,14 | 424,17 | +2,11 % |
| Survie mêlée | Pré-raid | 180 s | Oui | 590,99 | 597,06 | -1,02 % |
| Survie mêlée | Phase 1 | 180 s | Oui | 703,90 | 702,64 | +0,18 % |
| Survie mêlée | Pré-raid | 45 s | Oui | 830,87 | 854,64 | -2,78 % |
| Survie mêlée | Arme remplacée | 180 s | Oui | 608,10 | 612,65 | -0,74 % |
| Survie mêlée | Bijou retiré | 180 s | Oui | 578,22 | 581,32 | -0,53 % |
| Survie mêlée | Torse retiré | 180 s | Oui | 561,73 | 567,50 | -1,02 % |
| Survie hybride | Pré-raid | 180 s | Non | 433,03 | 421,50 | +2,74 % |
| Survie hybride | Pré-raid | 180 s | Oui | 619,33 | 628,62 | -1,48 % |
| Survie hybride | Phase 1 | 180 s | Oui | 788,05 | 798,90 | -1,36 % |
| Survie hybride | Pré-raid | 45 s | Oui | 901,43 | 913,69 | -1,34 % |
| Survie hybride | Arme remplacée | 180 s | Oui | 629,87 | 638,21 | -1,31 % |
| Survie hybride | Bijou retiré | 180 s | Oui | 604,82 | 613,43 | -1,40 % |
| Survie hybride | Torse retiré | 180 s | Oui | 583,82 | 587,98 | -0,71 % |
| Vindicte | Pré-raid | 180 s | Non | 382,52 | 392,94 | -2,65 % |
| Vindicte | Pré-raid | 180 s | Oui | 622,10 | 633,12 | -1,74 % |
| Vindicte | Phase 1 | 180 s | Oui | 704,77 | 702,54 | +0,32 % |
| Vindicte | Pré-raid | 45 s | Oui | 741,22 | 752,44 | -1,49 % |
| Vindicte | Arme remplacée | 180 s | Oui | 649,36 | 654,85 | -0,84 % |
| Vindicte | Bijou retiré | 180 s | Oui | 611,63 | 620,49 | -1,43 % |
| Vindicte | Torse retiré | 180 s | Oui | 580,79 | 605,00 | -4,00 % |
| Horion sacré | Pré-raid | 180 s | Non | 348,09 | 358,44 | -2,89 % |
| Horion sacré | Pré-raid | 180 s | Oui | 541,94 | 560,87 | -3,37 % |
| Horion sacré | Pré-raid | 45 s | Oui | 655,31 | 670,52 | -2,27 % |
| Horion sacré | Arme remplacée | 180 s | Oui | 563,69 | 585,11 | -3,66 % |
| Horion sacré | Bijou retiré | 180 s | Oui | 533,55 | 554,64 | -3,80 % |
| Horion sacré | Torse retiré | 180 s | Oui | 537,29 | 550,15 | -2,34 % |

### Dégâts du familier

Le modèle Maîtrise des bêtes pré-raid combat 180 secondes avec les buffs de raid. Chaque famille est comparée sur 500 combats par moteur. Les deux colonnes de DPS mesurent uniquement le familier permanent, sans les faucons. L’écart absolu moyen sur cette contribution est de 1,11 %. L’écart sur le total inclut le Chasseur, le familier et les faucons.

| Famille | DPS du familier RogueSim | DPS du familier WoWSims | Écart du familier | Écart du total |
| --- | ---: | ---: | ---: | ---: |
| Araignée | 163,36 | 164,19 | -0,51 % | -1,20 % |
| Charognard | 189,05 | 190,70 | -0,87 % | -1,31 % |
| Chauve-souris | 160,80 | 162,95 | -1,32 % | -1,73 % |
| Chien du Magma | 193,73 | 203,83 | -4,95 % | -2,70 % |
| Crabe | 180,24 | 181,00 | -0,42 % | -1,12 % |
| Crocilisque | 150,59 | 152,66 | -1,36 % | -1,75 % |
| Félin | 208,23 | 210,87 | -1,25 % | -1,34 % |
| Gorille | 153,51 | 155,60 | -1,35 % | -1,74 % |
| Haut-trotteur | 151,12 | 151,49 | -0,24 % | -1,62 % |
| Hyène | 150,59 | 152,66 | -1,36 % | -1,75 % |
| Loup | 160,38 | 160,84 | -0,28 % | -1,41 % |
| Oiseau de proie | 202,03 | 202,66 | -0,31 % | -1,06 % |
| Ours | 173,22 | 174,89 | -0,95 % | -1,48 % |
| Raptor | 207,79 | 209,43 | -0,78 % | -1,41 % |
| Renard | 155,00 | 155,58 | -0,37 % | -1,21 % |
| Sanglier | 136,00 | 137,88 | -1,36 % | -1,45 % |
| Scorpide | 174,87 | 177,14 | -1,28 % | -1,24 % |
| Serpent des vents | 199,02 | 197,56 | +0,74 % | -0,84 % |
| Tortue | 136,00 | 137,96 | -1,42 % | -1,77 % |

Le client Lua simulé contrôle aussi la reprise des sauvegardes EP, les changements de mode, l’import des talents, les huit onglets, les comparaisons de profils, les sacs, les infobulles et les favoris. Les tests EP vérifient séparément les poids fixes et les règles d’équipement.

## Comparaisons de DPS du Voleur

Sur les 28 configurations testées, l’écart absolu moyen entre les DPS est de **0,55 %** et le maximum de **1,49 %**. L’écart signé moyen de -0,44 % indique que RogueSim tend à sous-estimer les DPS sur cet échantillon. Le pourcentage prend le résultat de WoWSims comme dénominateur.

Les 11 caractéristiques vérifiées sur chaque configuration concordent à 0,00001 près. Il s’agit de la force, de l’agilité, de la puissance d’attaque, du toucher et du critique pour les attaques et les sorts, de l’expertise, du multiplicateur de hâte, de la pénétration d’armure et du bonus fixe aux dégâts physiques. Le critique tient compte du type d’arme en main droite.

## Résultats

Chaque moteur a simulé 1 000 combats indépendants par case de DPS. La graine de départ vaut 12345. Les générateurs des deux moteurs diffèrent. Les deux colonnes « Écart » donnent RogueSim par rapport à WoWSims.

| Profil | WoWSims sans raid | RogueSim sans raid | Écart | WoWSims raid | RogueSim raid | Écart |
|---|---:|---:|---:|---:|---:|---:|
| Mutilate · Pré-raid | 675,76 | 679,95 | +0,62 % | 1068,47 | 1068,70 | +0,02 % |
| Mutilate · BiS | 743,78 | 742,58 | -0,16 % | 1153,36 | 1151,49 | -0,16 % |
| Combat SS · Pré-raid | 592,02 | 590,42 | -0,27 % | 1018,00 | 1013,84 | -0,41 % |
| Combat SS · BiS | 686,30 | 683,29 | -0,44 % | 1152,87 | 1152,21 | -0,06 % |
| Backstab · Pré-raid | 598,26 | 598,36 | +0,02 % | 957,10 | 959,54 | +0,26 % |
| Backstab · BiS | 665,08 | 666,64 | +0,24 % | 1066,87 | 1068,79 | +0,18 % |
| Death Mark · Pré-raid | 705,27 | 695,75 | -1,35 % | 1160,46 | 1151,86 | -0,74 % |
| Death Mark · BiS | 796,04 | 789,03 | -0,88 % | 1278,96 | 1268,93 | -0,78 % |
| Combat Venom · Pré-raid | 625,12 | 622,72 | -0,38 % | 1045,88 | 1042,25 | -0,35 % |
| Combat Venom · BiS | 714,06 | 713,00 | -0,15 % | 1167,29 | 1169,71 | +0,21 % |
| Hemo Seal Fate · Pré-raid | 657,92 | 654,90 | -0,46 % | 1103,90 | 1097,74 | -0,56 % |
| Hemo Seal Fate · BiS | 732,07 | 727,22 | -0,66 % | 1204,43 | 1193,83 | -0,88 % |
| Death Mark + SnD · Pré-raid | 694,29 | 683,92 | -1,49 % | 1159,31 | 1146,32 | -1,12 % |
| Death Mark + SnD · BiS | 784,29 | 772,83 | -1,46 % | 1272,67 | 1258,38 | -1,12 % |

## Conditions et portée

- Voleur humain niveau 60, une cible niveau 63 de dos, 3 731 d’armure, durée 180 ± 5 secondes. Dans les deux séries, la cible subit Fracasser armure, Malédiction de témérité, Malédiction des éléments et Don d’Arthas. Les deux armes portent Poison instantané VI et Poison mortel IV, répartis selon le profil.
- La série « raid » ajoute les améliorations, consommables et deux pierres à aiguiser du scénario de référence. Elle correspond au bouton **Appliquer le raid** sans surcharge de poison. La série « sans raid » conserve les poisons et les affaiblissements de cible. Pour la reproduire, clique sur **Tout retirer** puis remets les deux poisons.
- Les douze premiers profils suivent les [ensembles de référence du simulateur](https://github.com/wowsims/forever/tree/784897e1083b0a2cb0cc1bba9c969c92bdd29cf6/ui/specs/rogue/dps/presets.ts). Les deux variantes Death Mark + SnD associent les talents avec Débiter aux équipements Hemorrhage disponibles. Ces deux configurations supplémentaires ont été exécutées dans les deux moteurs.
- Les résultats de référence viennent du [moteur Go](https://github.com/wowsims/forever/tree/784897e1083b0a2cb0cc1bba9c969c92bdd29cf6/sim/rogue) avec sa base intégrée et sa [rotation par défaut](https://github.com/wowsims/forever/tree/784897e1083b0a2cb0cc1bba9c969c92bdd29cf6/ui/specs/rogue/dps/apls/default.apl.json). La comparaison a utilisé Lua 5.1 hors jeu. Le seuil de 2 % sert au test de régression de ces profils. Il ne garantit aucune précision sur un autre équipement ou sur un combat réel.
- L’intervalle à 95 % affiché dans l’addon décrit le bruit d’échantillonnage, avec approximation normale. Il ne couvre ni les mécaniques absentes ni les différences de modèle. Pour deux configurations identiques, les mêmes graines donnent un écart nul. De petits gains peuvent rester plus faibles que les erreurs de modèle, même avec de nombreuses itérations.

## Couverture technique

Le test de catalogue construit des profils et lance des combats courts pour les objets et les enchantements. Il vérifie aussi la résolution de 17 601 associations d’objet et de suffixe. Les tests parcourent 54 talents, neuf races, huit types de créature et les entrées de buffs et consommables. Ce contrôle vérifie le fonctionnement du code. Les 28 comparaisons ci-dessus portent uniquement sur les profils du tableau.

Les 391 avertissements de la version 0.3.0 sont détaillés dans [EFFETS.csv](EFFETS.csv).

| État de l’effet | Objets | Enchantements |
|---|---:|---:|
| Modélisé avec les paramètres intégrés | 41 | 2 |
| Modélisé après saisie d’une fréquence | 15 | 1 |
| Sans apport retenu dans la rotation étudiée | 274 | 9 |
| Non simulé | 49 | 0 |

**64 objets et 1 enchantement** déclenchent encore un avertissement. [Effets-a-verifier.csv](Effets-a-verifier.csv) en donne la liste. Une fréquence manquante vaut zéro tant que l’utilisateur ne la renseigne pas. Les statistiques permanentes reconnues restent incluses. La catégorie hors rotation regroupe notamment soins, défense, contrôle et effets à distance.

Les tests en Lua lancent des combats avec chacun des 56 nouveaux objets et les trois enchantements. Ils contrôlent notamment le toucher en main gauche, un gardien, les fréquences manuelles et la condition de cible mécanique. Les gardiens, les déclenchements par sort et les dégâts périodiques restent des estimations. Les 28 références du tableau ne mesurent pas la précision individuelle des nouveaux effets.

## Disponibilité du contenu en 0.11.1

Le filtre utilise la [phase active](https://github.com/wowsims/forever/tree/784897e1083b0a2cb0cc1bba9c969c92bdd29cf6/ui/sim/constants/other.ts) et la [classification des objets et enchantements](https://github.com/wowsims/forever/tree/784897e1083b0a2cb0cc1bba9c969c92bdd29cf6/proto/ui.proto) de la même révision que le catalogue. À la publication de la 0.11.1, la phase 1 regroupait 3 809 objets et 173 enchantements. La valeur 2 indiquait une phase inconnue pour 323 objets et 31 enchantements. Le sélecteur permet de les inclure explicitement.

Les tests hors jeu contrôlent la liste des instances, la recherche d’un objet de Naxxramas, le filtrage des enchantements, la conservation des favoris et le retour au réglage par défaut. Une deuxième session Lua recharge le choix du personnage sauvegardé.

## Journal et mises à jour en 0.11.0

Le catalogue a été régénéré depuis [WoWSims Forever, révision 784897e1](https://github.com/wowsims/forever/tree/784897e1083b0a2cb0cc1bba9c969c92bdd29cf6). Cette version comprend 4 132 objets, 204 sorts d’application distincts et 3 076 objets de provenance connue. Le contrôle vérifie les 112 fréquences de déclenchement comparables par identifiant de pièce et de sort. Il vérifie la correspondance des données, sans garantir le comportement de chaque effet en combat. Les prix de 164 recettes ou produits peuvent être estimés si Auctionator possède une cotation complète.

Le test de Crusader vérifie que le survol et l’icône utilisent le sort d’application 20034. Le déclenchement Holy Strength 20007 reste un effet de combat. Les enchantements de gants et d’arme donnant 15 Agilité partagent l’effet 2564. Ils utilisent désormais leurs recettes respectives 25080 et 23800. La révision fournit aussi les fréquences de Riftbite et Excavator’s Brand. La cible générique n’incante pas, ce qui exclut le multiplicateur conditionnel de Riftbite.

Le journal est testé avec des changements de filtre, la recherche d’Onyxia, les phases, les écrans de prix et d’infobulles, puis un aller-retour entre le classement et une instance. Les sept modèles sont évalués sur la même fiche quand leurs armes le permettent. Le DPS d’une variante retenue est vérifié avec une simulation directe avant toute utilisation en jeu.

## Guide d’équipement et combats courts en 0.10.0

Le moteur attend la fin de la récupération globale pour le thé de chardon. La priorité de Poussée d’adrénaline sous Débiter reste applicable quand la technique raciale de camouflage est absente. Les douze tests supplémentaires comparent le DPS total, avec 1 000 combats par moteur et par cas. L’écart absolu moyen est de **0,50 %**, le maximum de **0,97 %**. Ces écarts portent sur les personnages complets. Ils ne mesurent pas isolément la précision de chaque déclenchement ou du gain entre deux pièces.

| Configuration | RogueSim | WoWSims | Écart |
|---|---:|---:|---:|
| Raid | 1013,84 | 1018,00 | -0,41 % |
| Donjon | 1287,35 | 1297,24 | -0,76 % |
| Trash | 1520,87 | 1528,14 | -0,48 % |
| Burst | 1312,52 | 1325,36 | -0,97 % |
| Fiery Weapon | 1008,23 | 1013,48 | -0,52 % |
| Felstriker | 1005,92 | 1012,21 | -0,62 % |
| Slayer's Crest | 1040,86 | 1044,97 | -0,39 % |
| Earthstrike | 1018,39 | 1022,46 | -0,40 % |
| Renataki | 996,33 | 1001,60 | -0,53 % |
| Darkmantle + Devilsaur | 1011,97 | 1014,76 | -0,28 % |
| Deathbringer + Felstriker | 1038,35 | 1042,19 | -0,37 % |
| Thunderfury | 1025,77 | 1029,27 | -0,34 % |

Les tests Lua vérifient les deux remplacements simultanés et les résultats individuels après permutation des objets dans le sac, l’enchantement porté, les filtres par source, le classement par instance, la lecture de la banque ouverte et une comparaison directe à 1 000 combats. Ils contrôlent aussi les prix absents, le survol avec Maj, les favoris, le changement de cible, les jets de groupe et l’interruption en combat.

Le test de persistance sérialise les données de sauvegarde et recharge le manifeste dans deux autres machines Lua. À conditions égales, la comparaison automatique et le guide ne relancent aucun combat pour la pièce testée. Une armure différente invalide les deux résultats.

Les événements du client, les infobulles, la banque et les prix d’Auctionator sont simulés dans les tests. Les aperçus utilisent des icônes de démonstration. La compatibilité avec les interfaces personnalisées et les temps réels dans WoW restent à contrôler en jeu.

## Capes à suffixe et épaules en 0.9.1

Le test reprend le modèle Combat SS pré-raid avec buffs de raid, Wyrmhide Spaulders sans enchantement et Serpentskin Cloak enchantée +3 Agilité. Chacun des deux moteurs simule 5 000 combats par configuration. Une seule pièce change à la fois. Les valeurs sont des variations moyennes de DPS pour ce modèle. Elles ne prédisent pas le résultat exact du personnage des captures.

| Remplacement | Cible | RogueSim | WoWSims Forever |
|---|---|---:|---:|
| Imperial Red Mantle | Générique | -10,48 | -11,28 |
| Imperial Red Mantle | Draconien | -17,19 | -18,01 |
| Wanderer’s Cloak of Power | Générique | +2,27 | +2,17 |

Le remplacement des épaules retire 1,5 point de toucher et 12 PA, ou 30 PA face à un draconien. Il apporte 4 Agilité et 15 Intelligence avant buffs. Pour les capes, le bonus 12733 apporte 26 PA et les deux pièces gardent +3 Agilité. Les cinq configurations concordent sur la PA effective, l’agilité et les deux valeurs de toucher. Le test Go inclut dans la PA effective les bonus spécifiques à la cible.

Les liens reconstitués couvrent les bonus Forever, les anciens suffixes, les liens tronqués, les bonus contradictoires, les sacs et les jets. L’audit teste la lecture des 17 601 couples du catalogue à partir de liens à plusieurs bonus. Le test de survol prolonge une série imprécise de 60 à 200 combats et vérifie la réutilisation des tirages en mémoire. La marge statistique reste approximative. Elle ne tient pas compte des limites du modèle.

## Ensembles et enchantements en 0.9.0

Sur le profil Combat SS pré-raid, chaque moteur a simulé 1 000 combats pour chacun des six équipements. Le toucher et la puissance d’attaque sont identiques dans les deux moteurs. Les colonnes de déclenchements indiquent le nombre moyen de regains d’énergie de Darkmantle par combat.

| Pièces équipées | Toucher | PA | Regains RogueSim | Regains WoWSims | DPS RogueSim | DPS WoWSims |
|---|---:|---:|---:|---:|---:|---:|
| 1 Devilsaur / 3 Darkmantle | 12,30 % | 1199 | 0,00 | 0,00 | 936,44 | 938,40 |
| 2 Devilsaur / 3 Darkmantle | 14,30 % | 1238 | 0,00 | 0,00 | 972,87 | 975,53 |
| 2 Devilsaur / 4 Darkmantle | 14,30 % | 1265 | 6,94 | 7,25 | 1013,84 | 1018,00 |
| 2 Devilsaur / 5 Darkmantle | 14,80 % | 1258 | 7,07 | 7,02 | 1006,36 | 1008,90 |
| 2 Devilsaur / 6 Darkmantle | 12,80 % | 1305 | 6,85 | 7,01 | 1008,25 | 1010,82 |
| 1 Devilsaur / 4 Darkmantle | 12,30 % | 1244 | 6,91 | 6,89 | 981,73 | 985,70 |

Les [gants et jambières Devilsaur](https://www.wowhead.com/forever/item=15063/devilsaur-gauntlets) donnent ensemble 2 % de toucher. Le [bonus de Darkmantle](https://github.com/wowsims/forever/blob/784897e1083b0a2cb0cc1bba9c969c92bdd29cf6/sim/common/forever/items_sets.go#L530-L581) peut rendre 20 points d’énergie dès quatre pièces, y compris sur une attaque réussie du Totem Furie-des-vents. Le bonus de 40 PA s’ajoute à six pièces. Le test Lua ajoute et retire les pièces une par une. Les totaux de PA du tableau dépendent également des statistiques propres aux pièces remplacées.

Les autres tests vérifient le déclenchement simultané de la perte d’un bonus et du gain d’un autre, les conditions de cible humanoïde, les coûts en énergie, le maintien de l’enchantement de chaque emplacement et l’absence de résultat trompeur quand l’enchantement porté est illisible. Ces tests ne garantissent pas la prise en charge exhaustive de tous les ensembles du jeu.

## Chained Essence of Eranikus en 0.8.2

L’objet 10455 déclenche le nuage 12766. Le [modèle de WoWSims Forever](https://github.com/wowsims/forever/tree/784897e1083b0a2cb0cc1bba9c969c92bdd29cf6/sim/common/forever/items_trinkets.go#L408-L444) et ses [tests du bijou](https://github.com/wowsims/forever/tree/784897e1083b0a2cb0cc1bba9c969c92bdd29cf6/sim/common/forever/items_trinkets_test.go#L365-L464) retiennent neuf pulsations du sort 1300240, de la seconde 2 à la seconde 18. Chaque pulsation vérifie le toucher des sorts et inflige 140 dégâts de Nature avant les modificateurs, doublés si la cible est un Troll. Le critique de base du voleur est nul pour ce sort. Le nuage ne bénéficie ni de sa puissance des sorts ni du critique de son équipement.

Les deux moteurs ont exécuté 1 000 combats de 180 secondes par cible, avec le profil Combat SS pré-raid en conditions de raid et le bijou dans le premier emplacement. Ce tableau isole le DPS du nuage sur une seule cible de niveau 63 présente pendant toute la durée de l’effet.

| Cible | RogueSim | WoWSims |
|---|---:|---:|
| Humanoïde | 7,50 | 7,51 |
| Troll | 15,00 | 15,02 |

Le test Lua vérifie également les deux emplacements, les combats courts, les ratés, le délai partagé des bijoux et la réutilisation après 600 secondes. Si une rotation personnalisée ne prévoit ni Débiter ni Marque de mort, RogueSim suppose que le bijou est utilisé dès sa disponibilité. Le simulateur reste monocible et suppose le bijou disponible au début de chaque combat.

## Couleurs des écarts en 0.8.1

Le test hors jeu compare deux emplacements d’une même arme. Un gain de 3,5 DPS avec une marge de 5,0 reste vert et porte un point d’interrogation dans l’infobulle. Une baisse de 8,0 DPS avec une marge de 2,0 apparaît en rouge. Le test vérifie aussi les valeurs nulles et les estimations, le détail du butin, la fenêtre de jet et la variation sur les onglets Personnage et Dégâts.

## Comparaison automatique en 0.8.0

Le mode auto utilise les mêmes profils, tirages et écarts appariés que **Sacs & butin**. Le calcul porte sur 60 combats par configuration avec une première estimation à 12. Il vise 2 ms de simulation par image en arrière-plan. Pour un survol, il utilise le budget de la fiche dans la limite de 5 ms. Ces budgets ne constituent pas une garantie de durée. Une simulation manuelle ou un jet de groupe peut interrompre le travail de fond. La file reprend hors combat.

Les tests hors jeu démarrent le mode auto sur un client simulé sans ouvrir RogueSim. Ils vérifient les sacs, les onglets de banque personnels et de compte, le retrait de ces onglets après fermeture et le calcul des liens reçus. Ils contrôlent les doublons, les enchantements et suffixes, l’invalidation après changement de cible ou de pièce portée et la conservation des résultats après une modification d’équipement limitée au simulateur.

Le test d’infobulle contrôle l’affichage du calcul en cours puis de la marge à 95 %, les deux emplacements d’une arme et le déplacement du curseur vers un autre objet. Il vérifie la conservation des lignes du client et des autres addons. Il ne valide pas le rendu exact, les performances en jeu ni chaque gestionnaire de sacs tiers. Les chiffres ci-dessus sur 1 000 combats et ci-dessous sur 2 000 combats concernent le modèle de calcul. La marge sur 60 combats est généralement plus grande.

## Infobulles de comparaison en 0.7.1

Le test reproduit le parcours **Sacs & butin → Essayer → Personnage → survol** avec la comparaison automatique du client simulée. La version 0.7.0 pouvait repositionner la première infobulle du jeu sur la seconde. La 0.7.1 utilise deux infobulles WoW réservées à RogueSim pour la pièce simulée et la pièce portée à l’emplacement choisi. Les cadres de comparaison du jeu restent sous le contrôle du client.

Le test couvre les deux mains, le deuxième anneau et le premier bijou à quatre positions ou largeurs d’écran. Il vérifie aussi la fermeture des infobulles lors du changement de page et l’arrivée tardive des données d’objet. Les mesures de placement utilisent des cadres simulés hors jeu. Le rendu avec les autres addons reste à vérifier dans WoW. Le moteur de calcul et les données de la 0.7.0 sont inchangés.

## Comparaison des sacs et du butin en 0.7.0

Pour contrôler les écarts de DPS indiqués pendant un jet, les deux moteurs ont simulé un Voleur humain Combat SS pré-raid en conditions de raid. La puissance des deux armes et les bonus d’ensemble sont recalculés pour chaque remplacement. Chacune des sept lignes a été jouée **2 000 fois dans chaque moteur**, avec la graine 12345. Ce test supplémentaire porte sur du matériel de démonstration. Les 28 références en tête de rapport restent calculées séparément.

| Configuration | DPS WoWSims | DPS RogueSim | Gain WoWSims | Gain RogueSim et marge à 95 % |
|---|---:|---:|---:|---:|
| Combat SS pré-raid | 1017,03 | 1014,31 | +0,00 | +0,00 ± 0,00 |
| Deathbringer en main droite | 1030,55 | 1026,61 | +13,52 | +12,30 ± 2,62 |
| Deathbringer en main gauche | 1007,57 | 1002,72 | -9,46 | -11,58 ± 2,64 |
| Deathbringer avec Croisé en main droite | 1052,48 | 1048,72 | +35,45 | +34,41 ± 2,76 |
| Deathbringer avec Croisé en main gauche | 1016,76 | 1015,24 | -0,27 | +0,93 ± 2,65 |
| Band of Fallen Ambition en anneau 1 | 1025,05 | 1020,37 | +8,03 | +6,06 ± 2,16 |
| Band of Fallen Ambition en anneau 2 | 1028,89 | 1024,30 | +11,87 | +9,99 ± 2,16 |

Les deux essais de Deathbringer sans enchantement sont désormais des témoins manuels. Les comparaisons de butin conservent automatiquement Croisé pour cet équipement. Pour Deathbringer (17068) sans enchantement, les deux moteurs trouvent un gain en main droite et une perte en main gauche. Après reprise de Croisé (1900) en main gauche, les deux résultats sont proches de zéro et de signes différents. RogueSim classe ce dernier cas comme incertain. Pour Band of Fallen Ambition (280212), les deux moteurs préfèrent remplacer le deuxième anneau. L’écart maximal entre les gains moyens des deux moteurs est de **2,12 DPS** sur ces cas.

Le point de départ utilise les pièces portées et la préparation de la fiche. Chaque variante change un seul emplacement. Le calcul associe chaque combat à son équivalent avec la même graine et estime l’incertitude de la différence. Pour deux emplacements valides, la marge utilise une correction de Bonferroni pour deux comparaisons. Les marges sont indicatives, en particulier lors de l’aperçu à 12 combats. Elles ne couvrent pas les erreurs de modélisation.

Les tests hors jeu contrôlent la lecture des sacs, les enchantements et suffixes des liens, les deux emplacements, les pièces uniques, les déplacements dans les sacs et les données de lien tardives. Les scénarios de jets couvrent la file d’attente, le décompte, la fermeture, l’expiration, la désactivation de la fenêtre, l’entrée et la sortie de combat. Le test de prolongation de 60 à 200 combats par configuration contrôle les résultats et le nombre d’itérations. Les boutons de jet et d’équipement du jeu restent indépendants. Les tests utilisent une imitation des événements du client Forever. La vérification visuelle et le chronométrage en jeu restent à faire.

## Icônes de la 0.6.0

Les tests vérifient les associations d’icônes des 204 enchantements, des pierres et huiles et des sources de dégâts rencontrées sur les 14 modèles. Les textures réelles et les infobulles WoW restent à contrôler dans le client.

## Correctif d’affichage 0.5.1

Le test de régression clique sur **Préparation**, **Tout retirer**, puis **Personnage**. Il vérifie les deux chemins de retour, les 16 combinaisons de poisons et de pierres des deux mains, un calcul sans préparation et la reprise de la navigation après une erreur d’affichage provoquée. Ce correctif ne modifiait pas le moteur de calcul.

## Fiche unique en 0.5.0

Sur le banc de test Lua 5.1, le personnage importé est un Voleur Combat et le modèle chargé est Mutilate BiS en raid. La 0.4.0 simule les deux. La 0.5.0 calcule uniquement la fiche affichée. La valeur de cette fiche est identique à 0,0000001 de DPS près dans les deux versions. Le nombre de combats passe de 400 à 200 et le temps de calcul de 1,46 s à 0,73 s. Les appels à la mise à jour avant la première estimation passent de 30 à 15. La durée réelle dans WoW dépend du client et du matériel.

Les tests du client simulé vérifient la reprise des sauvegardes 0.4, la modification de la fiche, le suivi des emplacements, les 14 préparations de raid, le retour au personnage, les infobulles différées, la rotation et le zoom du modèle, l’annulation du calcul, le cache et le DPS après une modification. Les aperçus utilisent une illustration originale et des icônes de démonstration. La validation visuelle 3D dans le client WoW reste à faire.

## Historique des performances de la 0.4.0

Le test compare les versions 0.3.0 et 0.4.0 en Lua 5.1 sur le même poste, à graines identiques. Les 1 400 combats du test principal et les 928 essais complémentaires conservent les mêmes DPS à 0,0000001 près pour les configurations communes. Le moteur évite de réévaluer les priorités quand aucune action ne peut encore se déclencher.

| Mesure hors jeu | 0.3.0 | 0.4.0 |
|---|---:|---:|
| Moteur seul, 50 combats sur chacune des 28 configurations | 11,14 s | 4,76 s |
| Première comparaison de 2 × 200 combats | 3,37 s | 1,47 s |
| Comparaison après un changement d’enchantement | 3,33 s | 0,71 s |
| Premier affichage, en appels à la mise à jour de l’interface | 675 | 29 |
| Résultat final, en appels à la mise à jour | 675 | 295 |
| Même calcul relancé à l’identique, en appels à la mise à jour | 665 | 1 |

Le moteur seul est **2,34 fois plus rapide** sur ce test. Après un changement d’enchantement sur l’essai, la réutilisation du calcul de référence porte ce facteur à **4,72**. Les durées incluent le temps d’exécution dans le banc de test, sans attente entre les images. Les mises à jour sont simulées avec un budget de 5 ms. Le premier affichage de la 0.4.0 est une estimation sur 20 combats. La 0.3.0 attendait le résultat final. La vitesse réelle dépend du client, du matériel et de la fréquence d’affichage.

