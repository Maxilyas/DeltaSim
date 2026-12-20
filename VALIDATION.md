# DeltaSim 0.18.0 • Comparaisons avec WoWSims Forever

## Lecture rapide

Références produites par le moteur Go de [WoWSims Forever](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527) à la révision `a7ab36f97602f194a3e91378d6ad7e82f8ed7527`, 1 000 combats par cas dans chaque moteur, hors jeu sous Lua 5.1. Aucune de ces valeurs n’est une mesure sur le client.

| Classe | Cas à une cible | Écart absolu moyen | Objectif de travail | Cas à plusieurs cibles | Écart absolu moyen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Voleur | 28 | 0,55 % | 0,30 % | 14 | 0,48 % |
| Chasseur | 35 | 1,13 % | 0,50 % | 25 | 1,75 % |
| Paladin | 13 | 0,98 % | 0,50 % | 10 | 1,65 % |

Les objectifs ne sont pas atteints. Une moyenne ne garantit pas un verdict : les cas défavorables ci-dessous et les écarts entre pièces comptent autant.

### Cas défavorables à une cible

| Rotation | Équipement | Durée | Buffs | Écart |
| --- | --- | ---: | --- | ---: |
| Survie hybride | Arme remplacée | 180 s | Oui | -3,58 % |
| Survie hybride | Phase 1 | 180 s | Oui | -3,24 % |
| Vindicte | Phase 1 | 180 s | Oui | +2,79 % |
| Vindicte | Pré-raid | 180 s | Non | -2,59 % |
| Survie hybride | Bijou retiré | 180 s | Oui | -2,55 % |
| Survie hybride | Pré-raid | 180 s | Oui | -2,28 % |
| Précision | Pré-raid | 180 s | Oui | +1,99 % |
| Survie mêlée | Pré-raid | 45 s | Oui | -1,90 % |

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
| Horion sacré | Torse retiré | -21,76 | -10,72 | -11,05 |
| Horion sacré | Arme remplacée | +14,51 | +24,24 | -9,73 |
| Survie hybride | Arme remplacée | +1,14 | +9,60 | -8,46 |
| Précision | Torse retiré | -34,62 | -26,22 | -8,40 |
| Vindicte | Torse retiré | -34,66 | -28,12 | -6,54 |

Corrigé dans cette version : l’Esprit des classes à mana (bonus racial humain de 10 % et Marque du fauve, 114 au lieu de 86 avec buffs), vérifié comme les autres caractéristiques. La mana dépensée et régénérée par combat rejoint la référence à quelques pour cent près. Trois règles de la référence accompagnent cette correction : la rotation est réévaluée après un temps de réaction quand rien n’est payable, ce qui laisse partir la technique la moins chère en premier ; Récupération rapide commence à l’impact de la Morsure de serpent ; le Jugement d’autorité peut être esquivé.

Causes identifiées, non corrigées :

- **Chasseur hybride et en mêlée.** Il manque environ 4 % de coups de mêlée dans les fenêtres de l’hybride, et les Entailles lacérantes perdent leurs dégâts restants à chaque renouvellement.
- **Chasseur Précision.** À faible mana, la référence laisse tomber la Morsure de serpent dans sept combats sur dix, le modèle dans un sur trois.
- **Paladin.** Le Sceau d’autorité et la Consécration du Horion restent 8 % et 13 % au-dessus de la référence par combat. Le changement d’arme et le retrait du torse du Horion sont mal évalués d’environ 10 DPS.
- **Torse retiré, Précision et Vindicte.** La perte modélisée dépasse celle de la référence de 8 et 7 DPS. La cause n’est pas isolée.

## Combats à plusieurs cibles

Profils pré-raid avec buffs, 180 secondes, 1 à 8 cibles identiques présentes pendant tout le combat (1 à 4 pour le Voleur, durée 180 ± 5 s). Le gain est l’écart avec le cas à une cible du même moteur. Le moteur de référence n’a ni renforts temporaires ni pause : ces deux réglages de DeltaSim sont couverts par des tests de cohérence, sans comparaison chiffrée.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur le gain |
| --- | ---: | ---: | ---: | ---: |
| Voleur | 14 | 0,48 % | 1,29 % | 1,83 DPS |
| Chasseur | 25 | 1,75 % | 4,73 % | 8,29 DPS |
| Paladin | 10 | 1,65 % | 2,69 % | 8,90 DPS |

| Profil | Cibles | DPS DeltaSim | DPS WoWSims | Écart | Gain DeltaSim | Gain WoWSims |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mutilate · Pré-raid | 1 | 1068,70 | 1068,47 | +0,02 % | +0,00 | +0,00 |
| Mutilate · Pré-raid | 2 | 1072,71 | 1074,30 | -0,15 % | +4,01 | +5,82 |
| Mutilate · Pré-raid | 4 | 1082,44 | 1079,65 | +0,26 % | +13,74 | +11,18 |
| Combat SS · Pré-raid | 1 | 1013,84 | 1018,00 | -0,41 % | +0,00 | +0,00 |
| Combat SS · Pré-raid | 2 | 1171,16 | 1169,86 | +0,11 % | +157,32 | +151,86 |
| Combat SS · Pré-raid | 4 | 1174,64 | 1180,59 | -0,50 % | +160,80 | +162,59 |
| Backstab · Pré-raid | 1 | 959,54 | 957,10 | +0,26 % | +0,00 | +0,00 |
| Backstab · Pré-raid | 2 | 1092,40 | 1091,89 | +0,05 % | +132,86 | +134,79 |
| Backstab · Pré-raid | 4 | 1099,71 | 1102,67 | -0,27 % | +140,17 | +145,57 |
| Death Mark · Pré-raid | 1 | 1151,86 | 1160,46 | -0,74 % | +0,00 | +0,00 |
| Death Mark · Pré-raid | 2 | 1154,83 | 1163,54 | -0,75 % | +2,97 | +3,08 |
| Death Mark · Pré-raid | 4 | 1162,09 | 1171,92 | -0,84 % | +10,22 | +11,46 |
| Combat Venom · Pré-raid | 1 | 1042,25 | 1045,88 | -0,35 % | +0,00 | +0,00 |
| Combat Venom · Pré-raid | 2 | 1192,79 | 1196,08 | -0,28 % | +150,53 | +150,20 |
| Combat Venom · Pré-raid | 4 | 1200,43 | 1201,75 | -0,11 % | +158,17 | +155,87 |
| Hemo Seal Fate · Pré-raid | 1 | 1097,74 | 1103,90 | -0,56 % | +0,00 | +0,00 |
| Hemo Seal Fate · Pré-raid | 2 | 1100,97 | 1106,76 | -0,52 % | +3,23 | +2,86 |
| Hemo Seal Fate · Pré-raid | 4 | 1108,33 | 1114,29 | -0,54 % | +10,59 | +10,40 |
| Death Mark + SnD · Pré-raid | 1 | 1146,32 | 1159,31 | -1,12 % | +0,00 | +0,00 |
| Death Mark + SnD · Pré-raid | 2 | 1147,42 | 1162,40 | -1,29 % | +1,10 | +3,08 |
| Death Mark + SnD · Pré-raid | 4 | 1157,20 | 1170,37 | -1,13 % | +10,88 | +11,06 |
| Précision | 1 | 654,62 | 641,86 | +1,99 % | +0,00 | +0,00 |
| Précision | 2 | 670,11 | 672,21 | -0,31 % | +15,49 | +30,36 |
| Précision | 3 | 705,62 | 710,54 | -0,69 % | +51,01 | +68,68 |
| Précision | 4 | 734,67 | 722,53 | +1,68 % | +80,05 | +80,68 |
| Précision | 5 | 749,87 | 738,87 | +1,49 % | +95,25 | +97,01 |
| Précision | 8 | 799,86 | 786,32 | +1,72 % | +145,24 | +144,47 |
| Maîtrise des bêtes | 1 | 709,38 | 708,30 | +0,15 % | +0,00 | +0,00 |
| Maîtrise des bêtes | 2 | 726,27 | 721,99 | +0,59 % | +16,89 | +13,69 |
| Maîtrise des bêtes | 3 | 761,99 | 753,75 | +1,09 % | +52,61 | +45,45 |
| Maîtrise des bêtes | 4 | 769,19 | 761,53 | +1,01 % | +59,81 | +53,23 |
| Maîtrise des bêtes | 5 | 784,15 | 775,68 | +1,09 % | +74,77 | +67,39 |
| Maîtrise des bêtes | 8 | 832,06 | 821,85 | +1,24 % | +122,69 | +113,56 |
| Survie distance | 1 | 530,71 | 528,42 | +0,43 % | +0,00 | +0,00 |
| Survie distance | 2 | 560,08 | 552,95 | +1,29 % | +29,37 | +24,53 |
| Survie distance | 3 | 595,43 | 588,00 | +1,26 % | +64,72 | +59,59 |
| Survie distance | 4 | 622,77 | 605,90 | +2,78 % | +92,06 | +77,49 |
| Survie distance | 5 | 639,98 | 622,30 | +2,84 % | +109,27 | +93,88 |
| Survie distance | 8 | 695,65 | 678,18 | +2,58 % | +164,94 | +149,77 |
| Survie mêlée | 1 | 596,90 | 603,37 | -1,07 % | +0,00 | +0,00 |
| Survie mêlée | 2 | 594,70 | 606,92 | -2,01 % | -2,19 | +3,55 |
| Survie mêlée | 3 | 604,73 | 620,53 | -2,55 % | +7,84 | +17,16 |
| Survie mêlée | 4 | 617,56 | 632,56 | -2,37 % | +20,67 | +29,19 |
| Survie mêlée | 5 | 642,63 | 662,84 | -3,05 % | +45,73 | +59,47 |
| Survie mêlée | 8 | 697,03 | 731,63 | -4,73 % | +100,14 | +128,26 |
| Survie hybride | 1 | 614,25 | 628,62 | -2,28 % | +0,00 | +0,00 |
| Survie hybride | 2 | 655,01 | 667,92 | -1,93 % | +40,75 | +39,31 |
| Survie hybride | 3 | 700,17 | 712,86 | -1,78 % | +85,92 | +84,24 |
| Survie hybride | 4 | 716,79 | 729,47 | -1,74 % | +102,54 | +100,85 |
| Survie hybride | 5 | 760,63 | 767,41 | -0,88 % | +146,38 | +138,79 |
| Survie hybride | 8 | 856,23 | 865,33 | -1,05 % | +241,98 | +236,71 |
| Vindicte | 1 | 633,83 | 633,12 | +0,11 % | +0,00 | +0,00 |
| Vindicte | 2 | 662,56 | 665,58 | -0,45 % | +28,73 | +32,46 |
| Vindicte | 3 | 692,39 | 697,85 | -0,78 % | +58,56 | +64,73 |
| Vindicte | 4 | 720,51 | 730,42 | -1,36 % | +86,68 | +97,30 |
| Vindicte | 5 | 727,10 | 739,45 | -1,67 % | +93,27 | +106,33 |
| Vindicte | 8 | 746,89 | 759,17 | -1,62 % | +113,06 | +126,05 |
| Horion sacré | 1 | 566,09 | 560,87 | +0,93 % | +0,00 | +0,00 |
| Horion sacré | 2 | 599,89 | 592,23 | +1,29 % | +33,80 | +31,36 |
| Horion sacré | 3 | 633,23 | 621,41 | +1,90 % | +67,14 | +60,54 |
| Horion sacré | 4 | 667,68 | 651,31 | +2,51 % | +101,59 | +90,44 |
| Horion sacré | 5 | 672,31 | 657,91 | +2,19 % | +106,21 | +97,04 |
| Horion sacré | 8 | 696,62 | 678,36 | +2,69 % | +130,53 | +117,49 |

Mécaniques alignées sur la référence dans cette version : le Déluge de lames recopie aussi la frappe du Totem Furie-des-vents, que la Marque de mort continue d’ignorer ; le Piment souffle-de-dragon touche chaque cible ; le Chasseur en mêlée pose le Piège explosif dès deux cibles et canalise Salve dès cinq ; la frappe de Furie-des-vents du Chasseur est une attaque spéciale sans érafle ; Tranchant du prédateur n’augmente plus les critiques des coups blancs ; Discipline du survivant réduit la recharge des pièges et non leur coût ; la Consécration du Paladin Vindicte garde sa place dans la rotation quel que soit le nombre de cibles. Restent approximatifs : les techniques de zone des familiers, la Consécration du Paladin Horion (16 % au-dessus de la référence par lancer) et le Chasseur en mêlée à huit cibles.

## Tenue, Combat et Bilan

`tests/scenarios.py` exécute trois scénarios par classe dans le client simulé, sur les fichiers de l’archive. **Tenue** : chaque fiche construite par la recherche est contrôlée contre l’inventaire physique (exemplaires, objets uniques, mains, enchantement du slot porté), le parcours exhaustif est recompté indépendamment et les paires d’armes sont essayées ensemble. **Combat** : une cible, des renforts absents ou une pause vide redonnent le résultat monocible à l’identique ; limites par technique, fenêtres de renforts, pause et bornes de saisie. **Bilan** : l’imitation de `C_DamageMeter` suit la documentation Blizzard, ses valeurs protégées échouent à la moindre utilisation ; aucune lecture en combat, aucune donnée d’un autre joueur conservée, un combat illisible est signalé au lieu d’être remplacé par le précédent. Un balayage statique vérifie l’absence d’appel pour équiper, acheter, lancer un jet, écrire dans le chat ou lire le journal de combat. Ces contrôles ne remplacent pas un essai sur le client.

## Chasseur et Paladin

Comparaison hors jeu avec les moteurs [Chasseur](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/hunter) et [Paladin](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/paladin) et les rotations des deux spécialisations DPS de la révision `a7ab36f97602f194a3e91378d6ad7e82f8ed7527`. Les deux moteurs utilisent chacun 1 000 combats par configuration. Le personnage est humain, de niveau 60, face à une cible générique de niveau 63 avec 3 731 d’armure. Les affaiblissements sont activés, sans consommables. Les cas de 45 ou 180 secondes ont une durée fixe.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les variations de DPS |
| --- | ---: | ---: | ---: | ---: |
| Chasseur | 35 | 1,13 % | 3,58 % | 2,97 DPS |
| Paladin | 13 | 0,98 % | 2,79 % | 5,19 DPS |

Les caractéristiques calculées avant combat ont été vérifiées pour les 48 cas. Sur cet échantillon, l’écart absolu moyen de DPS est de **1,09 %**. Ces comparaisons servent au développement et ne garantissent pas la précision pour une autre combinaison. Elles ne constituent pas une mesure en jeu. Les déplacements du Chasseur hybride, le choix des rangs à faible mana, les familiers et le calendrier des sceaux restent approximatifs. Les effets spéciaux et ensembles ne sont pas tous couverts.

### Écart lors d’un changement de pièce

Chaque variante reprend la configuration pré-raid avec buffs sur 180 secondes. Une seule pièce change et les remplacements conservent le même enchantement. La dernière colonne donne la différence entre les deux variations. Les deux moteurs donnent le même sens de variation dans **21 cas sur 21**. Une petite différence mérite une vérification, même si les deux DPS totaux sont proches.

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
| Précision | Arme remplacée | +20,00 | +20,67 | -0,67 |
| Précision | Bijou retiré | -11,85 | -10,92 | -0,93 |
| Précision | Torse retiré | -34,62 | -26,22 | -8,40 |
| Maîtrise des bêtes | Arme remplacée | +23,17 | +21,42 | +1,75 |
| Maîtrise des bêtes | Bijou retiré | -11,92 | -10,13 | -1,80 |
| Maîtrise des bêtes | Torse retiré | -38,81 | -40,11 | +1,29 |
| Survie distance | Arme remplacée | +23,49 | +18,17 | +5,32 |
| Survie distance | Bijou retiré | -9,41 | -9,12 | -0,29 |
| Survie distance | Torse retiré | -31,29 | -32,91 | +1,63 |
| Survie mêlée | Arme remplacée | +7,13 | +9,28 | -2,14 |
| Survie mêlée | Bijou retiré | -15,27 | -13,33 | -1,94 |
| Survie mêlée | Torse retiré | -30,19 | -26,29 | -3,91 |
| Survie hybride | Arme remplacée | +1,14 | +9,60 | -8,46 |
| Survie hybride | Bijou retiré | -16,46 | -15,18 | -1,28 |
| Survie hybride | Torse retiré | -35,81 | -40,64 | +4,82 |
| Vindicte | Arme remplacée | +22,93 | +21,73 | +1,19 |
| Vindicte | Bijou retiré | -12,45 | -12,63 | +0,18 |
| Vindicte | Torse retiré | -34,66 | -28,12 | -6,54 |
| Horion sacré | Arme remplacée | +14,51 | +24,24 | -9,73 |
| Horion sacré | Bijou retiré | -8,66 | -6,23 | -2,42 |
| Horion sacré | Torse retiré | -21,76 | -10,72 | -11,05 |

### Résultats des combats

| Rotation | Équipement | Durée | Buffs | DPS DeltaSim | DPS WoWSims | Écart |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Précision | Pré-raid | 180 s | Non | 510,06 | 506,51 | +0,70 % |
| Précision | Pré-raid | 180 s | Oui | 654,62 | 641,86 | +1,99 % |
| Précision | Phase 1 | 180 s | Oui | 792,04 | 786,56 | +0,70 % |
| Précision | Pré-raid | 45 s | Oui | 910,85 | 907,42 | +0,38 % |
| Précision | Arme remplacée | 180 s | Oui | 674,61 | 662,52 | +1,82 % |
| Précision | Bijou retiré | 180 s | Oui | 642,76 | 630,93 | +1,88 % |
| Précision | Torse retiré | 180 s | Oui | 620,00 | 615,64 | +0,71 % |
| Maîtrise des bêtes | Pré-raid | 180 s | Non | 581,71 | 578,04 | +0,63 % |
| Maîtrise des bêtes | Pré-raid | 180 s | Oui | 709,38 | 708,30 | +0,15 % |
| Maîtrise des bêtes | Phase 1 | 180 s | Oui | 844,76 | 847,54 | -0,33 % |
| Maîtrise des bêtes | Pré-raid | 45 s | Oui | 938,14 | 933,43 | +0,50 % |
| Maîtrise des bêtes | Arme remplacée | 180 s | Oui | 732,55 | 729,72 | +0,39 % |
| Maîtrise des bêtes | Bijou retiré | 180 s | Oui | 697,45 | 698,17 | -0,10 % |
| Maîtrise des bêtes | Torse retiré | 180 s | Oui | 670,56 | 668,19 | +0,36 % |
| Survie distance | Pré-raid | 180 s | Non | 407,62 | 404,45 | +0,78 % |
| Survie distance | Pré-raid | 180 s | Oui | 530,71 | 528,42 | +0,43 % |
| Survie distance | Phase 1 | 180 s | Oui | 662,74 | 656,23 | +0,99 % |
| Survie distance | Pré-raid | 45 s | Oui | 747,33 | 743,68 | +0,49 % |
| Survie distance | Arme remplacée | 180 s | Oui | 554,21 | 546,59 | +1,39 % |
| Survie distance | Bijou retiré | 180 s | Oui | 521,31 | 519,29 | +0,39 % |
| Survie distance | Torse retiré | 180 s | Oui | 499,42 | 495,50 | +0,79 % |
| Survie mêlée | Pré-raid | 180 s | Non | 427,82 | 431,20 | -0,78 % |
| Survie mêlée | Pré-raid | 180 s | Oui | 596,90 | 603,37 | -1,07 % |
| Survie mêlée | Phase 1 | 180 s | Oui | 692,13 | 702,66 | -1,50 % |
| Survie mêlée | Pré-raid | 45 s | Oui | 849,60 | 866,07 | -1,90 % |
| Survie mêlée | Arme remplacée | 180 s | Oui | 604,03 | 612,65 | -1,41 % |
| Survie mêlée | Bijou retiré | 180 s | Oui | 581,62 | 590,04 | -1,43 % |
| Survie mêlée | Torse retiré | 180 s | Oui | 566,70 | 577,09 | -1,80 % |
| Survie hybride | Pré-raid | 180 s | Non | 421,57 | 421,50 | +0,02 % |
| Survie hybride | Pré-raid | 180 s | Oui | 614,25 | 628,62 | -2,28 % |
| Survie hybride | Phase 1 | 180 s | Oui | 773,03 | 798,90 | -3,24 % |
| Survie hybride | Pré-raid | 45 s | Oui | 908,82 | 913,69 | -0,53 % |
| Survie hybride | Arme remplacée | 180 s | Oui | 615,39 | 638,21 | -3,58 % |
| Survie hybride | Bijou retiré | 180 s | Oui | 597,80 | 613,43 | -2,55 % |
| Survie hybride | Torse retiré | 180 s | Oui | 578,44 | 587,98 | -1,62 % |
| Vindicte | Pré-raid | 180 s | Non | 382,77 | 392,94 | -2,59 % |
| Vindicte | Pré-raid | 180 s | Oui | 633,83 | 633,12 | +0,11 % |
| Vindicte | Phase 1 | 180 s | Oui | 722,13 | 702,54 | +2,79 % |
| Vindicte | Pré-raid | 45 s | Oui | 744,22 | 752,44 | -1,09 % |
| Vindicte | Arme remplacée | 180 s | Oui | 656,76 | 654,85 | +0,29 % |
| Vindicte | Bijou retiré | 180 s | Oui | 621,38 | 620,49 | +0,14 % |
| Vindicte | Torse retiré | 180 s | Oui | 599,17 | 605,00 | -0,96 % |
| Horion sacré | Pré-raid | 180 s | Non | 362,82 | 358,44 | +1,22 % |
| Horion sacré | Pré-raid | 180 s | Oui | 566,09 | 560,87 | +0,93 % |
| Horion sacré | Pré-raid | 45 s | Oui | 672,59 | 670,52 | +0,31 % |
| Horion sacré | Arme remplacée | 180 s | Oui | 580,60 | 585,11 | -0,77 % |
| Horion sacré | Bijou retiré | 180 s | Oui | 557,44 | 554,64 | +0,51 % |
| Horion sacré | Torse retiré | 180 s | Oui | 544,33 | 550,15 | -1,06 % |

### Dégâts du familier

Le modèle Maîtrise des bêtes pré-raid combat 180 secondes avec les buffs de raid. Chaque famille est comparée sur 500 combats par moteur. Les deux colonnes de DPS mesurent uniquement le familier permanent, sans les faucons. L’écart absolu moyen sur cette contribution est de 1,10 %. L’écart sur le total inclut le Chasseur, le familier et les faucons.

| Famille | DPS du familier DeltaSim | DPS du familier WoWSims | Écart du familier | Écart du total |
| --- | ---: | ---: | ---: | ---: |
| Araignée | 163,17 | 164,19 | -0,62 % | +0,15 % |
| Charognard | 188,60 | 190,70 | -1,10 % | +0,32 % |
| Chauve-souris | 161,41 | 162,95 | -0,94 % | -0,10 % |
| Chien du Magma | 193,68 | 203,83 | -4,98 % | -1,18 % |
| Crabe | 179,47 | 181,00 | -0,85 % | +0,48 % |
| Crocilisque | 151,16 | 152,66 | -0,98 % | -0,09 % |
| Félin | 208,76 | 210,87 | -1,00 % | +0,28 % |
| Gorille | 154,09 | 155,60 | -0,97 % | -0,10 % |
| Haut-trotteur | 150,17 | 151,49 | -0,87 % | +0,09 % |
| Hyène | 151,16 | 152,66 | -0,98 % | -0,09 % |
| Loup | 159,37 | 160,84 | -0,92 % | +0,27 % |
| Oiseau de proie | 201,17 | 202,66 | -0,74 % | +0,47 % |
| Ours | 173,27 | 174,89 | -0,93 % | +0,29 % |
| Raptor | 207,85 | 209,43 | -0,75 % | +0,28 % |
| Renard | 155,66 | 155,58 | +0,05 % | +0,43 % |
| Sanglier | 136,51 | 137,88 | -0,99 % | +0,24 % |
| Scorpide | 174,63 | 177,14 | -1,42 % | +0,22 % |
| Serpent des vents | 198,98 | 197,56 | +0,72 % | +0,70 % |
| Tortue | 136,51 | 137,96 | -1,05 % | -0,09 % |

Le client Lua simulé contrôle aussi la reprise des sauvegardes EP, les changements de mode, l’import des talents, les neuf onglets, les comparaisons de profils, les sacs, les infobulles et les favoris. Les tests EP vérifient séparément les poids fixes et les règles d’équipement.

## Comparaisons de DPS du Voleur

Sur les 28 configurations testées, l’écart absolu moyen entre les DPS est de **0,55 %** et le maximum de **1,49 %**. L’écart signé moyen de -0,44 % indique que DeltaSim tend à sous-estimer les DPS sur cet échantillon. Le pourcentage prend le résultat de WoWSims comme dénominateur.

Les 11 caractéristiques vérifiées sur chaque configuration concordent à 0,00001 près. Il s’agit de la force, de l’agilité, de la puissance d’attaque, du toucher et du critique pour les attaques et les sorts, de l’expertise, du multiplicateur de hâte, de la pénétration d’armure et du bonus fixe aux dégâts physiques. Le critique tient compte du type d’arme en main droite.

## Résultats

Chaque moteur a simulé 1 000 combats indépendants par case de DPS. La graine de départ vaut 12345. Les générateurs des deux moteurs diffèrent. Les deux colonnes « Écart » donnent DeltaSim par rapport à WoWSims.

| Profil | WoWSims sans raid | DeltaSim sans raid | Écart | WoWSims raid | DeltaSim raid | Écart |
|---|---:|---:|---:|---:|---:|---:|
| Mutilate · Pré-raid | 675,76 | 679,95 | +0,62 % | 1068,47 | 1068,70 | +0,02 % |
| Mutilate · BiS | 743,78 | 742,58 | -0,16 % | 1153,36 | 1151,49 | -0,16 % |
| Combat SS · Pré-raid | 592,02 | 590,42 | -0,27 % | 1018,00 | 1013,84 | -0,41 % |
| Combat SS · BiS | 686,30 | 683,29 | -0,44 % | 1152,87 | 1152,21 | -0,06 % |
| Backstab · Pré-raid | 598,26 | 598,36 | +0,02 % | 957,10 | 959,54 | +0,26 % |
| Backstab · BiS | 665,08 | 666,64 | +0,24 % | 1066,87 | 1068,79 | +0,18 % |
| Death Mark · Pré-raid | 705,27 | 695,75 | -1,35 % | 1160,46 | 1151,86 | -0,74 % |
| Death Mark · BiS | 795,80 | 788,93 | -0,86 % | 1278,29 | 1268,78 | -0,74 % |
| Combat Venom · Pré-raid | 625,12 | 622,72 | -0,38 % | 1045,88 | 1042,25 | -0,35 % |
| Combat Venom · BiS | 714,06 | 713,00 | -0,15 % | 1167,29 | 1169,71 | +0,21 % |
| Hemo Seal Fate · Pré-raid | 657,92 | 654,90 | -0,46 % | 1103,90 | 1097,74 | -0,56 % |
| Hemo Seal Fate · BiS | 731,82 | 727,10 | -0,64 % | 1203,93 | 1193,68 | -0,85 % |
| Death Mark + SnD · Pré-raid | 694,29 | 683,92 | -1,49 % | 1159,31 | 1146,32 | -1,12 % |
| Death Mark + SnD · BiS | 784,31 | 772,71 | -1,48 % | 1272,33 | 1258,22 | -1,11 % |

## Conditions et portée

- Voleur humain niveau 60, une cible niveau 63 de dos, 3 731 d’armure, durée 180 ± 5 secondes. Dans les deux séries, la cible subit Fracasser armure, Malédiction de témérité, Malédiction des éléments et Don d’Arthas. Les deux armes portent Poison instantané VI et Poison mortel IV, répartis selon le profil.
- La série « raid » ajoute les améliorations, consommables et deux pierres à aiguiser du scénario de référence. Elle correspond au bouton **Appliquer le raid** sans surcharge de poison. La série « sans raid » conserve les poisons et les affaiblissements de cible. Pour la reproduire, clique sur **Tout retirer** puis remets les deux poisons.
- Les douze premiers profils suivent les [ensembles de référence du simulateur](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/ui/specs/rogue/dps/presets.ts). Les deux variantes Death Mark + SnD associent les talents avec Débiter aux équipements Hemorrhage disponibles. Ces deux configurations supplémentaires ont été exécutées dans les deux moteurs.
- Les résultats de référence viennent du [moteur Go](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/rogue) avec sa base intégrée et sa [rotation par défaut](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/ui/specs/rogue/dps/apls/default.apl.json). La comparaison a utilisé Lua 5.1 hors jeu. Le seuil de 2 % sert au test de régression de ces profils. Il ne garantit aucune précision sur un autre équipement ou sur un combat réel.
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

**59 objets et 1 enchantement** déclenchent encore un avertissement. [Effets-a-verifier.csv](Effets-a-verifier.csv) en donne la liste. Une fréquence manquante vaut zéro tant que l’utilisateur ne la renseigne pas. Les statistiques permanentes reconnues restent incluses. La catégorie hors rotation regroupe notamment soins, défense, contrôle et effets à distance.

Les tests en Lua lancent des combats avec chacun des 56 nouveaux objets et les trois enchantements. Ils contrôlent notamment le toucher en main gauche, un gardien, les fréquences manuelles et la condition de cible mécanique. Les gardiens, les déclenchements par sort et les dégâts périodiques restent des estimations. Les 28 références du tableau ne mesurent pas la précision individuelle des nouveaux effets.

## Disponibilité du contenu en 0.11.1

Le filtre utilise la [phase active](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/ui/sim/constants/other.ts) et la [classification des objets et enchantements](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/proto/ui.proto) de la même révision que le catalogue. À la publication de la 0.11.1, la phase 1 regroupait 3 809 objets et 173 enchantements. La valeur 2 indiquait une phase inconnue pour 323 objets et 31 enchantements. Le sélecteur permet de les inclure explicitement.

Les tests hors jeu contrôlent la liste des instances, la recherche d’un objet de Naxxramas, le filtrage des enchantements, la conservation des favoris et le retour au réglage par défaut. Une deuxième session Lua recharge le choix du personnage sauvegardé.

## Journal et mises à jour en 0.11.0

Le catalogue a été régénéré depuis [WoWSims Forever, révision a7ab36f9](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527). Cette version comprend 4 132 objets, 204 sorts d’application distincts et 3 076 objets de provenance connue. Le contrôle vérifie les 112 fréquences de déclenchement comparables par identifiant de pièce et de sort. Il vérifie la correspondance des données, sans garantir le comportement de chaque effet en combat. Les prix de 164 recettes ou produits peuvent être estimés si Auctionator possède une cotation complète.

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

Les [gants et jambières Devilsaur](https://www.wowhead.com/forever/item=15063/devilsaur-gauntlets) donnent ensemble 2 % de toucher. Le [bonus de Darkmantle](https://github.com/wowsims/forever/blob/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/common/forever/items_sets.go#L530-L581) peut rendre 20 points d’énergie dès quatre pièces, y compris sur une attaque réussie du Totem Furie-des-vents. Le bonus de 40 PA s’ajoute à six pièces. Le test Lua ajoute et retire les pièces une par une. Les totaux de PA du tableau dépendent également des statistiques propres aux pièces remplacées.

Les autres tests vérifient le déclenchement simultané de la perte d’un bonus et du gain d’un autre, les conditions de cible humanoïde, les coûts en énergie, le maintien de l’enchantement de chaque emplacement et l’absence de résultat trompeur quand l’enchantement porté est illisible. Ces tests ne garantissent pas la prise en charge exhaustive de tous les ensembles du jeu.

## Chained Essence of Eranikus en 0.8.2

L’objet 10455 déclenche le nuage 12766. Le [modèle de WoWSims Forever](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/common/forever/items_trinkets.go#L408-L444) et ses [tests du bijou](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/common/forever/items_trinkets_test.go#L365-L464) retiennent neuf pulsations du sort 1300240, de la seconde 2 à la seconde 18. Chaque pulsation vérifie le toucher des sorts et inflige 140 dégâts de Nature avant les modificateurs, doublés si la cible est un Troll. Le critique de base du voleur est nul pour ce sort. Le nuage ne bénéficie ni de sa puissance des sorts ni du critique de son équipement.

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

