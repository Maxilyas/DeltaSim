# DeltaSim 0.27.1 • Comparaisons avec WoWSims Forever

DeltaSim rejoue dans le jeu les règles de [WoWSims Forever](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527), le simulateur de la communauté, à la révision `a7ab36f97602f194a3e91378d6ad7e82f8ed7527`. Ce rapport compare les deux moteurs sur les mêmes personnages et les mêmes combats. Il est écrit par `tools/package.py` à partir des fichiers de résultats de `tests/`. Tout est joué hors jeu, sous Lua 5.1 : aucune de ces valeurs n’est une mesure sur le client.

## En bref

| Classe | Cas à une cible | Écart absolu moyen | Objectif de travail | Cas à plusieurs cibles | Écart absolu moyen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Voleur | 28 | 0,24 % | 0,30 % | 14 | 0,17 % |
| Chasseur | 35 | 0,30 % | 0,50 % | 25 | 0,80 % |
| Paladin | 13 | 0,47 % | 0,50 % | 10 | 0,30 % |
| Mage | 72 | 0,20 % | 0,50 % | 30 | 0,20 % |
| Guerrier | 46 | 0,20 % | 0,50 % | 15 | 0,11 % |

Les objectifs de travail à une cible sont atteints, avec peu de marge. Une moyenne ne garantit pas un verdict : les cas défavorables, les écarts entre pièces et les combats à plusieurs cibles comptent autant.

**Comment lire ces nombres.**

- Un écart est celui de DeltaSim, en part du résultat de WoWSims.
- DeltaSim joue 1 000 combats par cas. WoWSims aussi, sauf pour le Mage (4 000) et le Guerrier (5 000). Le hasard seul explique 0,1 à 0,4 % d’écart.
- Chaque cas a sa propre graine, tirée de son nom. Une seule pour tous ferait bouger tous les écarts ensemble ([pourquoi](docs/MOTEUR.md#écart-avec-wowsims)).
- « Pré-raid » et « Phase 1 » sont les tenues que publie WoWSims. « Buffs » : les améliorations d’un raid.
- Les règles de chaque classe, et ce qui n’est pas expliqué : [Voleur, Chasseur, Paladin](docs/VOLEUR-CHASSEUR-PALADIN.md), [Mage](docs/MAGE.md), [Guerrier](docs/GUERRIER.md).

### Les cas les moins bons

À une cible, pour le Chasseur, le Paladin et le Guerrier :

| Rotation | Équipement | Durée | Buffs | Écart |
| --- | --- | ---: | --- | ---: |
| Vindicte | Pré-raid | 45 s | Oui | +1,16 % |
| Précision | Pré-raid | 45 s | Oui | -0,93 % |
| Horion sacré | Pré-raid | 180 s | Non | -0,82 % |
| Fureur, arme à deux mains | Pré-raid | 45 s | Oui | +0,82 % |
| Survie mêlée | Arme remplacée | 180 s | Oui | -0,75 % |
| Précision | Torse retiré | 180 s | Oui | -0,73 % |
| Survie hybride | Pré-raid | 180 s | Non | +0,71 % |
| Vindicte | Pré-raid | 180 s | Non | -0,70 % |

Quand une seule pièce change :

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
| Précision | Torse retiré | -31,18 | -26,22 | -4,96 |
| Survie mêlée | Arme remplacée | +6,51 | +9,28 | -2,76 |
| Fureur, arme à deux mains | Bottes remplacées | -0,39 | -2,79 | +2,40 |
| Armes | Arme remplacée | +9,59 | +11,93 | -2,34 |
| Vindicte | Torse retiré | -30,22 | -28,12 | -2,10 |

### Durée variable

Les mêmes 94 cas avec une durée tirée à ± 5 secondes, comme l’addon le fait par défaut (`tests/varied_check.py`).

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les changements de pièce | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Chasseur | 35 | 0,28 % | 0,95 % | 0,83 DPS | 4,71 DPS |
| Paladin | 13 | 0,36 % | 1,09 % | 1,08 DPS | 1,80 DPS |
| Guerrier | 46 | 0,20 % | 0,66 % | 0,83 DPS | 2,56 DPS |

## Combats à plusieurs cibles

Profils pré-raid avec buffs, 180 secondes, 1 à 8 cibles identiques présentes pendant tout le combat, 1 à 4 pour le Voleur. Le gain est l’écart avec le cas à une cible du même moteur. WoWSims n’a ni renforts temporaires ni pause : ces deux réglages n’ont aucune référence.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur le gain |
| --- | ---: | ---: | ---: | ---: |
| Voleur | 14 | 0,17 % | 0,36 % | 1,23 DPS |
| Chasseur | 25 | 0,80 % | 2,14 % | 5,36 DPS |
| Paladin | 10 | 0,30 % | 0,52 % | 0,97 DPS |
| Guerrier | 15 | 0,11 % | 0,32 % | 1,66 DPS |

| Profil | Cibles | DPS DeltaSim | DPS WoWSims | Écart | Gain DeltaSim | Gain WoWSims |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mutilate · Pré-raid | 1 | 1070,47 | 1068,47 | +0,19 % | +0,00 | +0,00 |
| Mutilate · Pré-raid | 2 | 1074,81 | 1074,30 | +0,05 % | +4,34 | +5,82 |
| Mutilate · Pré-raid | 4 | 1083,52 | 1079,65 | +0,36 % | +13,05 | +11,18 |
| Combat SS · Pré-raid | 1 | 1016,07 | 1018,00 | -0,19 % | +0,00 | +0,00 |
| Combat SS · Pré-raid | 2 | 1170,33 | 1169,86 | +0,04 % | +154,26 | +151,86 |
| Combat SS · Pré-raid | 4 | 1177,87 | 1180,59 | -0,23 % | +161,80 | +162,59 |
| Backstab · Pré-raid | 1 | 956,01 | 957,10 | -0,11 % | +0,00 | +0,00 |
| Backstab · Pré-raid | 2 | 1090,96 | 1091,89 | -0,09 % | +134,95 | +134,79 |
| Backstab · Pré-raid | 4 | 1099,44 | 1102,67 | -0,29 % | +143,43 | +145,57 |
| Death Mark · Pré-raid | 1 | 1159,29 | 1160,46 | -0,10 % | +0,00 | +0,00 |
| Death Mark · Pré-raid | 2 | 1162,61 | 1163,54 | -0,08 % | +3,33 | +3,08 |
| Death Mark · Pré-raid | 4 | 1169,25 | 1171,92 | -0,23 % | +9,96 | +11,46 |
| Combat Venom · Pré-raid | 1 | 1040,58 | 1045,88 | -0,51 % | +0,00 | +0,00 |
| Combat Venom · Pré-raid | 2 | 1192,09 | 1196,08 | -0,33 % | +151,51 | +150,20 |
| Combat Venom · Pré-raid | 4 | 1199,52 | 1201,75 | -0,19 % | +158,94 | +155,87 |
| Hemo Seal Fate · Pré-raid | 1 | 1102,70 | 1103,90 | -0,11 % | +0,00 | +0,00 |
| Hemo Seal Fate · Pré-raid | 2 | 1106,33 | 1106,76 | -0,04 % | +3,63 | +2,86 |
| Hemo Seal Fate · Pré-raid | 4 | 1113,61 | 1114,29 | -0,06 % | +10,92 | +10,40 |
| Death Mark + SnD · Pré-raid | 1 | 1157,29 | 1159,31 | -0,17 % | +0,00 | +0,00 |
| Death Mark + SnD · Pré-raid | 2 | 1160,76 | 1162,40 | -0,14 % | +3,47 | +3,08 |
| Death Mark + SnD · Pré-raid | 4 | 1167,71 | 1170,37 | -0,23 % | +10,41 | +11,06 |
| Précision | 1 | 642,68 | 641,86 | +0,13 % | +0,00 | +0,00 |
| Précision | 2 | 664,98 | 672,21 | -1,08 % | +22,30 | +30,36 |
| Précision | 3 | 702,44 | 710,54 | -1,14 % | +59,77 | +68,68 |
| Précision | 4 | 728,56 | 722,53 | +0,83 % | +85,88 | +80,68 |
| Précision | 5 | 745,29 | 738,87 | +0,87 % | +102,62 | +97,01 |
| Précision | 8 | 795,63 | 786,32 | +1,18 % | +152,95 | +144,47 |
| Maîtrise des bêtes | 1 | 707,44 | 708,30 | -0,12 % | +0,00 | +0,00 |
| Maîtrise des bêtes | 2 | 722,77 | 721,99 | +0,11 % | +15,33 | +13,69 |
| Maîtrise des bêtes | 3 | 759,24 | 753,75 | +0,73 % | +51,80 | +45,45 |
| Maîtrise des bêtes | 4 | 765,09 | 761,53 | +0,47 % | +57,65 | +53,23 |
| Maîtrise des bêtes | 5 | 780,93 | 775,68 | +0,68 % | +73,50 | +67,39 |
| Maîtrise des bêtes | 8 | 828,49 | 821,85 | +0,81 % | +121,05 | +113,56 |
| Survie distance | 1 | 528,38 | 528,42 | -0,01 % | +0,00 | +0,00 |
| Survie distance | 2 | 554,96 | 552,95 | +0,36 % | +26,58 | +24,53 |
| Survie distance | 3 | 591,92 | 588,00 | +0,67 % | +63,53 | +59,59 |
| Survie distance | 4 | 607,18 | 605,90 | +0,21 % | +78,80 | +77,49 |
| Survie distance | 5 | 625,34 | 622,30 | +0,49 % | +96,96 | +93,88 |
| Survie distance | 8 | 680,40 | 678,18 | +0,33 % | +152,01 | +149,77 |
| Survie mêlée | 1 | 602,50 | 603,37 | -0,15 % | +0,00 | +0,00 |
| Survie mêlée | 2 | 602,00 | 606,92 | -0,81 % | -0,50 | +3,55 |
| Survie mêlée | 3 | 617,01 | 620,53 | -0,57 % | +14,52 | +17,16 |
| Survie mêlée | 4 | 628,99 | 632,56 | -0,57 % | +26,49 | +29,19 |
| Survie mêlée | 5 | 662,01 | 662,84 | -0,12 % | +59,51 | +59,47 |
| Survie mêlée | 8 | 730,43 | 731,63 | -0,16 % | +127,93 | +128,26 |
| Survie hybride | 1 | 630,82 | 628,62 | +0,35 % | +0,00 | +0,00 |
| Survie hybride | 2 | 673,65 | 667,92 | +0,86 % | +42,83 | +39,31 |
| Survie hybride | 3 | 723,81 | 712,86 | +1,54 % | +92,99 | +84,24 |
| Survie hybride | 4 | 738,53 | 729,47 | +1,24 % | +107,71 | +100,85 |
| Survie hybride | 5 | 783,36 | 767,41 | +2,08 % | +152,54 | +138,79 |
| Survie hybride | 8 | 883,87 | 865,33 | +2,14 % | +253,05 | +236,71 |
| Vindicte | 1 | 635,02 | 633,12 | +0,30 % | +0,00 | +0,00 |
| Vindicte | 2 | 667,92 | 665,58 | +0,35 % | +32,90 | +32,46 |
| Vindicte | 3 | 700,89 | 697,85 | +0,44 % | +65,88 | +64,73 |
| Vindicte | 4 | 733,89 | 730,42 | +0,47 % | +98,87 | +97,30 |
| Vindicte | 5 | 741,26 | 739,45 | +0,24 % | +106,24 | +106,33 |
| Vindicte | 8 | 763,13 | 759,17 | +0,52 % | +128,11 | +126,05 |
| Horion sacré | 1 | 562,11 | 560,87 | +0,22 % | +0,00 | +0,00 |
| Horion sacré | 2 | 592,59 | 592,23 | +0,06 % | +30,48 | +31,36 |
| Horion sacré | 3 | 623,06 | 621,41 | +0,27 % | +60,95 | +60,54 |
| Horion sacré | 4 | 653,56 | 651,31 | +0,35 % | +91,45 | +90,44 |
| Horion sacré | 5 | 659,72 | 657,91 | +0,27 % | +97,61 | +97,04 |
| Horion sacré | 8 | 678,12 | 678,36 | -0,04 % | +116,01 | +117,49 |
| Fureur, deux armes | 1 | 828,63 | 830,05 | -0,17 % | +0,00 | +0,00 |
| Fureur, deux armes | 2 | 1025,84 | 1025,82 | +0,00 % | +197,22 | +195,77 |
| Fureur, deux armes | 3 | 1122,33 | 1122,24 | +0,01 % | +293,70 | +292,20 |
| Fureur, deux armes | 4 | 1217,07 | 1215,73 | +0,11 % | +388,44 | +385,69 |
| Fureur, deux armes | 5 | 1217,07 | 1215,31 | +0,14 % | +388,44 | +385,26 |
| Fureur, deux armes | 8 | 1217,07 | 1215,18 | +0,16 % | +388,44 | +385,13 |
| Fureur, arme à deux mains | 1 | 833,94 | 832,51 | +0,17 % | +0,00 | +0,00 |
| Fureur, arme à deux mains | 2 | 991,87 | 989,14 | +0,28 % | +157,93 | +156,63 |
| Fureur, arme à deux mains | 3 | 1081,01 | 1080,98 | +0,00 % | +247,06 | +248,47 |
| Fureur, arme à deux mains | 4 | 1186,90 | 1188,00 | -0,09 % | +352,95 | +355,49 |
| Fureur, arme à deux mains | 5 | 1186,90 | 1184,81 | +0,18 % | +352,95 | +352,31 |
| Fureur, arme à deux mains | 8 | 1186,90 | 1186,57 | +0,03 % | +352,95 | +354,06 |
| Armes | 1 | 893,86 | 894,87 | -0,11 % | +0,00 | +0,00 |
| Armes | 2 | 1086,53 | 1090,05 | -0,32 % | +192,67 | +195,17 |
| Armes | 3 | 1173,57 | 1175,07 | -0,13 % | +279,70 | +280,20 |
| Armes | 4 | 1261,03 | 1260,49 | +0,04 % | +367,17 | +365,62 |
| Armes | 5 | 1261,03 | 1262,35 | -0,10 % | +367,17 | +367,47 |
| Armes | 8 | 1261,03 | 1261,23 | -0,02 % | +367,17 | +366,35 |

## Chasseur, Paladin et Guerrier

Avec les moteurs [Chasseur](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/hunter), [Paladin](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/paladin) et [Guerrier](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/warrior) et leurs rotations d’origine. Un humain de niveau 60 face à une cible de niveau 63, 3 731 d’armure, affaiblie par le raid, sans consommables. Durée fixe.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les changements de pièce |
| --- | ---: | ---: | ---: | ---: |
| Chasseur | 35 | 0,30 % | 0,93 % | 1,32 DPS |
| Paladin | 13 | 0,47 % | 1,16 % | 1,28 DPS |
| Guerrier | 46 | 0,20 % | 0,82 % | 0,89 DPS |

Les caractéristiques avant le combat sont les mêmes dans les 94 cas.

### Une pièce changée

La tenue pré-raid avec buffs, sur 180 secondes. Une seule pièce change, et garde l’enchantement de celle qu’elle remplace. Les deux moteurs donnent le même sens dans **40 cas sur 40**.

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
| Précision | Arme remplacée | +19,79 | +20,67 | -0,88 |
| Précision | Bijou retiré | -10,45 | -10,92 | +0,48 |
| Précision | Torse retiré | -31,18 | -26,22 | -4,96 |
| Maîtrise des bêtes | Arme remplacée | +19,81 | +21,42 | -1,61 |
| Maîtrise des bêtes | Bijou retiré | -9,78 | -10,13 | +0,34 |
| Maîtrise des bêtes | Torse retiré | -40,48 | -40,11 | -0,37 |
| Survie distance | Arme remplacée | +20,00 | +18,17 | +1,82 |
| Survie distance | Bijou retiré | -9,86 | -9,12 | -0,74 |
| Survie distance | Torse retiré | -32,03 | -32,91 | +0,88 |
| Survie mêlée | Arme remplacée | +6,51 | +9,28 | -2,76 |
| Survie mêlée | Bijou retiré | -14,57 | -13,33 | -1,24 |
| Survie mêlée | Torse retiré | -27,44 | -26,29 | -1,15 |
| Survie hybride | Arme remplacée | +9,90 | +9,60 | +0,30 |
| Survie hybride | Bijou retiré | -15,54 | -15,18 | -0,35 |
| Survie hybride | Torse retiré | -38,74 | -40,64 | +1,89 |
| Vindicte | Arme remplacée | +20,31 | +21,73 | -1,43 |
| Vindicte | Bijou retiré | -13,24 | -12,63 | -0,61 |
| Vindicte | Torse retiré | -30,22 | -28,12 | -2,10 |
| Horion sacré | Arme remplacée | +22,85 | +24,24 | -1,39 |
| Horion sacré | Bijou retiré | -8,28 | -6,23 | -2,05 |
| Horion sacré | Torse retiré | -10,83 | -10,72 | -0,11 |
| Fureur, deux armes | Arme remplacée | +25,51 | +25,27 | +0,24 |
| Fureur, deux armes | Arme gauche remplacée | +12,50 | +10,93 | +1,57 |
| Fureur, deux armes | Bijou retiré | -21,32 | -22,30 | +0,98 |
| Fureur, deux armes | Torse retiré | -48,08 | -48,70 | +0,61 |
| Fureur, deux armes | Anneau remplacé | +10,94 | +10,85 | +0,09 |
| Fureur, deux armes | Bottes remplacées | +8,47 | +7,00 | +1,47 |
| Fureur, deux armes | Enchantement d’arme retiré | -36,70 | -38,14 | +1,43 |
| Fureur, arme à deux mains | Arme remplacée | +20,98 | +21,06 | -0,08 |
| Fureur, arme à deux mains | Bijou retiré | -18,82 | -19,16 | +0,34 |
| Fureur, arme à deux mains | Torse retiré | -44,13 | -44,27 | +0,14 |
| Fureur, arme à deux mains | Anneau remplacé | +7,22 | +5,89 | +1,33 |
| Fureur, arme à deux mains | Bottes remplacées | -0,39 | -2,79 | +2,40 |
| Fureur, arme à deux mains | Enchantement d’arme retiré | -36,86 | -38,14 | +1,27 |
| Armes | Arme remplacée | +9,59 | +11,93 | -2,34 |
| Armes | Bijou retiré | -18,97 | -19,10 | +0,13 |
| Armes | Torse retiré | -42,30 | -41,61 | -0,69 |
| Armes | Anneau remplacé | +6,24 | +6,45 | -0,21 |
| Armes | Bottes remplacées | -1,51 | -1,41 | -0,10 |
| Armes | Enchantement d’arme retiré | -37,99 | -36,56 | -1,43 |

### Chaque combat

| Rotation | Équipement | Durée | Buffs | DPS DeltaSim | DPS WoWSims | Écart |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Précision | Pré-raid | 180 s | Non | 507,31 | 506,51 | +0,16 % |
| Précision | Pré-raid | 180 s | Oui | 642,34 | 641,86 | +0,08 % |
| Précision | Phase 1 | 180 s | Oui | 782,19 | 786,56 | -0,56 % |
| Précision | Pré-raid | 45 s | Oui | 898,95 | 907,42 | -0,93 % |
| Précision | Arme remplacée | 180 s | Oui | 662,13 | 662,52 | -0,06 % |
| Précision | Bijou retiré | 180 s | Oui | 631,90 | 630,93 | +0,15 % |
| Précision | Torse retiré | 180 s | Oui | 611,16 | 615,64 | -0,73 % |
| Maîtrise des bêtes | Pré-raid | 180 s | Non | 579,78 | 578,04 | +0,30 % |
| Maîtrise des bêtes | Pré-raid | 180 s | Oui | 707,80 | 708,30 | -0,07 % |
| Maîtrise des bêtes | Phase 1 | 180 s | Oui | 843,31 | 847,54 | -0,50 % |
| Maîtrise des bêtes | Pré-raid | 45 s | Oui | 932,89 | 933,43 | -0,06 % |
| Maîtrise des bêtes | Arme remplacée | 180 s | Oui | 727,61 | 729,72 | -0,29 % |
| Maîtrise des bêtes | Bijou retiré | 180 s | Oui | 698,02 | 698,17 | -0,02 % |
| Maîtrise des bêtes | Torse retiré | 180 s | Oui | 667,33 | 668,19 | -0,13 % |
| Survie distance | Pré-raid | 180 s | Non | 403,50 | 404,45 | -0,23 % |
| Survie distance | Pré-raid | 180 s | Oui | 527,33 | 528,42 | -0,20 % |
| Survie distance | Phase 1 | 180 s | Oui | 657,19 | 656,23 | +0,15 % |
| Survie distance | Pré-raid | 45 s | Oui | 741,34 | 743,68 | -0,31 % |
| Survie distance | Arme remplacée | 180 s | Oui | 547,33 | 546,59 | +0,14 % |
| Survie distance | Bijou retiré | 180 s | Oui | 517,47 | 519,29 | -0,35 % |
| Survie distance | Torse retiré | 180 s | Oui | 495,30 | 495,50 | -0,04 % |
| Survie mêlée | Pré-raid | 180 s | Non | 430,66 | 431,20 | -0,13 % |
| Survie mêlée | Pré-raid | 180 s | Oui | 601,53 | 603,37 | -0,31 % |
| Survie mêlée | Phase 1 | 180 s | Oui | 700,44 | 702,66 | -0,32 % |
| Survie mêlée | Pré-raid | 45 s | Oui | 867,21 | 866,07 | +0,13 % |
| Survie mêlée | Arme remplacée | 180 s | Oui | 608,04 | 612,65 | -0,75 % |
| Survie mêlée | Bijou retiré | 180 s | Oui | 586,96 | 590,04 | -0,52 % |
| Survie mêlée | Torse retiré | 180 s | Oui | 574,09 | 577,09 | -0,52 % |
| Survie hybride | Pré-raid | 180 s | Non | 424,48 | 421,50 | +0,71 % |
| Survie hybride | Pré-raid | 180 s | Oui | 629,36 | 628,62 | +0,12 % |
| Survie hybride | Phase 1 | 180 s | Oui | 801,18 | 798,90 | +0,29 % |
| Survie hybride | Pré-raid | 45 s | Oui | 917,64 | 913,69 | +0,43 % |
| Survie hybride | Arme remplacée | 180 s | Oui | 639,26 | 638,21 | +0,16 % |
| Survie hybride | Bijou retiré | 180 s | Oui | 613,82 | 613,43 | +0,06 % |
| Survie hybride | Torse retiré | 180 s | Oui | 590,61 | 587,98 | +0,45 % |
| Vindicte | Pré-raid | 180 s | Non | 390,19 | 392,94 | -0,70 % |
| Vindicte | Pré-raid | 180 s | Oui | 631,36 | 633,12 | -0,28 % |
| Vindicte | Phase 1 | 180 s | Oui | 700,96 | 702,54 | -0,23 % |
| Vindicte | Pré-raid | 45 s | Oui | 761,20 | 752,44 | +1,16 % |
| Vindicte | Arme remplacée | 180 s | Oui | 651,67 | 654,85 | -0,49 % |
| Vindicte | Bijou retiré | 180 s | Oui | 618,12 | 620,49 | -0,38 % |
| Vindicte | Torse retiré | 180 s | Oui | 601,14 | 605,00 | -0,64 % |
| Horion sacré | Pré-raid | 180 s | Non | 355,51 | 358,44 | -0,82 % |
| Horion sacré | Pré-raid | 180 s | Oui | 563,19 | 560,87 | +0,41 % |
| Horion sacré | Pré-raid | 45 s | Oui | 672,86 | 670,52 | +0,35 % |
| Horion sacré | Arme remplacée | 180 s | Oui | 586,04 | 585,11 | +0,16 % |
| Horion sacré | Bijou retiré | 180 s | Oui | 554,91 | 554,64 | +0,05 % |
| Horion sacré | Torse retiré | 180 s | Oui | 552,36 | 550,15 | +0,40 % |
| Fureur, deux armes | Pré-raid | 180 s | Non | 529,02 | 529,51 | -0,09 % |
| Fureur, deux armes | Pré-raid | 180 s | Oui | 828,26 | 830,05 | -0,21 % |
| Fureur, deux armes | Phase 1 | 180 s | Non | 611,00 | 611,92 | -0,15 % |
| Fureur, deux armes | Phase 1 | 180 s | Oui | 968,14 | 968,36 | -0,02 % |
| Fureur, deux armes | Pré-raid | 45 s | Non | 578,53 | 581,07 | -0,44 % |
| Fureur, deux armes | Pré-raid | 45 s | Oui | 904,04 | 901,62 | +0,27 % |
| Fureur, deux armes | Phase 1 | 45 s | Non | 654,83 | 655,90 | -0,16 % |
| Fureur, deux armes | Phase 1 | 45 s | Oui | 1032,48 | 1031,27 | +0,12 % |
| Fureur, deux armes | Pré-raid | 300 s | Oui | 827,81 | 828,53 | -0,09 % |
| Fureur, deux armes | Arme remplacée | 180 s | Oui | 853,78 | 855,32 | -0,18 % |
| Fureur, deux armes | Arme gauche remplacée | 180 s | Oui | 840,76 | 840,98 | -0,03 % |
| Fureur, deux armes | Bijou retiré | 180 s | Oui | 806,94 | 807,75 | -0,10 % |
| Fureur, deux armes | Torse retiré | 180 s | Oui | 780,18 | 781,35 | -0,15 % |
| Fureur, deux armes | Anneau remplacé | 180 s | Oui | 839,20 | 840,89 | -0,20 % |
| Fureur, deux armes | Bottes remplacées | 180 s | Oui | 836,74 | 837,05 | -0,04 % |
| Fureur, deux armes | Enchantement d’arme retiré | 180 s | Oui | 791,56 | 791,91 | -0,04 % |
| Fureur, arme à deux mains | Pré-raid | 180 s | Non | 447,75 | 446,38 | +0,31 % |
| Fureur, arme à deux mains | Pré-raid | 180 s | Oui | 830,12 | 832,51 | -0,29 % |
| Fureur, arme à deux mains | Phase 1 | 180 s | Non | 518,47 | 515,76 | +0,53 % |
| Fureur, arme à deux mains | Phase 1 | 180 s | Oui | 947,28 | 948,59 | -0,14 % |
| Fureur, arme à deux mains | Pré-raid | 45 s | Non | 481,66 | 483,59 | -0,40 % |
| Fureur, arme à deux mains | Pré-raid | 45 s | Oui | 887,71 | 880,52 | +0,82 % |
| Fureur, arme à deux mains | Phase 1 | 45 s | Non | 564,38 | 563,98 | +0,07 % |
| Fureur, arme à deux mains | Phase 1 | 45 s | Oui | 1009,62 | 1008,13 | +0,15 % |
| Fureur, arme à deux mains | Pré-raid | 300 s | Oui | 830,03 | 831,18 | -0,14 % |
| Fureur, arme à deux mains | Arme remplacée | 180 s | Oui | 851,10 | 853,56 | -0,29 % |
| Fureur, arme à deux mains | Bijou retiré | 180 s | Oui | 811,30 | 813,35 | -0,25 % |
| Fureur, arme à deux mains | Torse retiré | 180 s | Oui | 786,00 | 788,24 | -0,28 % |
| Fureur, arme à deux mains | Anneau remplacé | 180 s | Oui | 837,35 | 838,39 | -0,12 % |
| Fureur, arme à deux mains | Bottes remplacées | 180 s | Oui | 829,73 | 829,71 | +0,00 % |
| Fureur, arme à deux mains | Enchantement d’arme retiré | 180 s | Oui | 793,26 | 794,37 | -0,14 % |
| Armes | Pré-raid | 180 s | Non | 532,82 | 532,38 | +0,08 % |
| Armes | Pré-raid | 180 s | Oui | 897,16 | 894,87 | +0,26 % |
| Armes | Phase 1 | 180 s | Non | 595,04 | 596,01 | -0,16 % |
| Armes | Phase 1 | 180 s | Oui | 1005,77 | 1004,79 | +0,10 % |
| Armes | Pré-raid | 45 s | Non | 539,88 | 541,47 | -0,29 % |
| Armes | Pré-raid | 45 s | Oui | 886,34 | 884,55 | +0,20 % |
| Armes | Phase 1 | 45 s | Non | 604,39 | 605,99 | -0,26 % |
| Armes | Phase 1 | 45 s | Oui | 992,85 | 997,62 | -0,48 % |
| Armes | Pré-raid | 300 s | Oui | 894,21 | 895,23 | -0,11 % |
| Armes | Arme remplacée | 180 s | Oui | 906,75 | 906,80 | -0,01 % |
| Armes | Bijou retiré | 180 s | Oui | 878,19 | 875,78 | +0,28 % |
| Armes | Torse retiré | 180 s | Oui | 854,86 | 853,27 | +0,19 % |
| Armes | Anneau remplacé | 180 s | Oui | 903,40 | 901,33 | +0,23 % |
| Armes | Bottes remplacées | 180 s | Oui | 895,65 | 893,47 | +0,24 % |
| Armes | Enchantement d’arme retiré | 180 s | Oui | 859,17 | 858,31 | +0,10 % |

### Les familiers du Chasseur

Maîtrise des bêtes pré-raid avec buffs, 180 secondes, 500 combats par moteur et par famille. Les deux colonnes de DPS mesurent le familier seul, sans les faucons : 0,26 % d’écart en moyenne. Le total compte le Chasseur, le familier et les faucons.

| Famille | DPS du familier DeltaSim | DPS du familier WoWSims | Écart du familier | Écart du total |
| --- | ---: | ---: | ---: | ---: |
| Araignée | 165,03 | 164,19 | +0,51 % | -0,23 % |
| Charognard | 190,09 | 190,70 | -0,32 % | -0,11 % |
| Chauve-souris | 162,31 | 162,95 | -0,39 % | -0,31 % |
| Chien du Magma | 204,55 | 203,83 | +0,35 % | -0,28 % |
| Crabe | 181,18 | 181,00 | +0,10 % | +0,19 % |
| Crocilisque | 152,06 | 152,66 | -0,40 % | -0,49 % |
| Félin | 211,17 | 210,87 | +0,14 % | +0,18 % |
| Gorille | 155,59 | 155,60 | -0,01 % | -0,17 % |
| Haut-trotteur | 150,89 | 151,49 | -0,40 % | -0,42 % |
| Hyène | 152,51 | 152,66 | -0,10 % | -0,38 % |
| Loup | 161,85 | 160,84 | +0,63 % | +0,09 % |
| Oiseau de proie | 202,94 | 202,66 | +0,14 % | +0,00 % |
| Ours | 174,35 | 174,89 | -0,31 % | +0,00 % |
| Raptor | 209,18 | 209,43 | -0,11 % | -0,32 % |
| Renard | 156,35 | 155,58 | +0,49 % | +0,19 % |
| Sanglier | 138,08 | 137,88 | +0,15 % | -0,17 % |
| Scorpide | 176,92 | 177,14 | -0,13 % | +0,15 % |
| Serpent des vents | 197,60 | 197,56 | +0,02 % | -0,22 % |
| Tortue | 137,67 | 137,96 | -0,21 % | -0,13 % |

## Mage

Avec le [moteur du Mage](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/mage) et ses listes de priorités : six spécialisations, tenue pré-raid et tenue de raid, seul, en raid ou avec tous les consommables, six peuples, 45, 180 et 300 secondes. Les changements remplacent une ou plusieurs pièces de la tenue pré-raid. Les deux bijoux d’un même temps de recharge partent ici dans l’ordre de leurs emplacements, comme dans WoWSims.

| Spécialisation | Une cible, écart moyen | Maximum | Changement de pièce, erreur moyenne | Maximum | Deux à huit cibles | Durée variable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Toutes** | 0,20 % | 0,93 % | 0,74 DPS | 3,07 DPS | 0,20 % | 0,19 % |
| Arcanes | 0,14 % | 0,40 % | 0,64 DPS | 1,21 DPS | 0,24 % | 0,22 % |
| Arcanes et Feu | 0,17 % | 0,41 % | — | — | 0,23 % | 0,18 % |
| Feu | 0,28 % | 0,93 % | 0,84 DPS | 2,67 DPS | 0,25 % | 0,21 % |
| Givrefeu | 0,15 % | 0,35 % | 0,63 DPS | 0,99 DPS | 0,12 % | 0,15 % |
| Givre | 0,11 % | 0,37 % | 0,75 DPS | 3,07 DPS | 0,18 % | 0,14 % |
| Givre, économe en mana | 0,35 % | 0,58 % | — | — | 0,19 % | 0,28 % |

## Voleur

Avec le [moteur du Voleur](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/rogue) et sa [rotation par défaut](https://github.com/wowsims/forever/blob/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/ui/specs/rogue/dps/apls/default.apl.json). Sur 28 profils, l’écart absolu moyen est de **0,24 %**, le maximum de **0,78 %** et l’écart signé moyen de -0,15 %.

| Profil | WoWSims sans raid | DeltaSim sans raid | Écart | WoWSims raid | DeltaSim raid | Écart |
|---|---:|---:|---:|---:|---:|---:|
| Mutilate · Pré-raid | 675,76 | 679,35 | +0,53 % | 1068,47 | 1069,73 | +0,12 % |
| Mutilate · BiS | 743,78 | 741,16 | -0,35 % | 1153,36 | 1149,75 | -0,31 % |
| Combat SS · Pré-raid | 592,02 | 591,25 | -0,13 % | 1018,00 | 1013,56 | -0,44 % |
| Combat SS · BiS | 686,30 | 684,39 | -0,28 % | 1152,87 | 1152,82 | -0,00 % |
| Backstab · Pré-raid | 598,26 | 598,47 | +0,04 % | 957,10 | 958,25 | +0,12 % |
| Backstab · BiS | 665,08 | 665,77 | +0,10 % | 1066,87 | 1066,47 | -0,04 % |
| Death Mark · Pré-raid | 705,27 | 701,72 | -0,50 % | 1160,46 | 1160,14 | -0,03 % |
| Death Mark · BiS | 795,80 | 795,00 | -0,10 % | 1278,29 | 1279,59 | +0,10 % |
| Combat Venom · Pré-raid | 625,12 | 622,33 | -0,45 % | 1045,88 | 1041,16 | -0,45 % |
| Combat Venom · BiS | 714,06 | 712,77 | -0,18 % | 1167,29 | 1169,21 | +0,17 % |
| Hemo Seal Fate · Pré-raid | 657,92 | 658,30 | +0,06 % | 1103,90 | 1103,22 | -0,06 % |
| Hemo Seal Fate · BiS | 731,82 | 731,48 | -0,05 % | 1203,93 | 1204,08 | +0,01 % |
| Death Mark + SnD · Pré-raid | 694,29 | 688,88 | -0,78 % | 1159,31 | 1154,88 | -0,38 % |
| Death Mark + SnD · BiS | 784,31 | 779,50 | -0,61 % | 1272,33 | 1269,27 | -0,24 % |

- Voleur humain de niveau 60, de dos face à une cible de niveau 63, 3 731 d’armure, 180 ± 5 secondes. Dans les deux séries, la cible subit Fracasser armure, Malédiction de témérité, Malédiction des éléments et Don d’Arthas, et les deux armes portent Poison instantané VI et Poison mortel IV, répartis selon le profil. La série « raid » ajoute les améliorations, les consommables et deux pierres à aiguiser.
- Les douze premiers profils suivent les [ensembles publiés](https://github.com/wowsims/forever/blob/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/ui/specs/rogue/dps/presets.ts). Les deux variantes Death Mark + SnD associent les talents avec Débiter aux équipements Hemorrhage, et ont été jouées dans les deux moteurs.
- Onze caractéristiques sont vérifiées sur chaque profil, à 0,00001 près.

### Une pièce ou un ensemble à la fois

Toutes ces séries partent du profil Combat pré-raid en conditions de raid.

**Butin**, 2 000 combats par moteur. Les armes sans Croisé sont des témoins : l’addon garde toujours l’enchantement porté. L’écart le plus grand entre les deux gains est de 1,53 DPS. Sur Deathbringer avec Croisé en main gauche, la référence elle-même n’est précise qu’à 2,40 DPS près.

| Configuration | DPS WoWSims | DPS DeltaSim | Gain WoWSims | Gain DeltaSim et marge |
|---|---:|---:|---:|---:|
| Combat SS pré-raid | 1017,03 | 1014,47 | +0,00 | +0,00 ± 0,00 |
| Deathbringer en main droite | 1030,55 | 1026,94 | +13,52 | +12,47 ± 0,98 |
| Deathbringer en main gauche | 1007,57 | 1003,80 | -9,46 | -10,67 ± 1,31 |
| Deathbringer avec Croisé en main droite | 1052,48 | 1049,01 | +35,45 | +34,54 ± 0,96 |
| Deathbringer avec Croisé en main gauche | 1016,76 | 1015,73 | -0,27 | +1,26 ± 1,31 |
| Band of Fallen Ambition en anneau 1 | 1025,05 | 1021,27 | +8,03 | +6,80 ± 0,38 |
| Band of Fallen Ambition en anneau 2 | 1028,89 | 1025,11 | +11,87 | +10,64 ± 0,32 |

**Combats courts et effets**, 1 000 combats. Les quatre premières lignes durent 180, 45, 15 et 30 secondes. L’écart absolu moyen est de 0,51 %, le maximum de 0,84 %.

| Configuration | DeltaSim | WoWSims | Écart |
|---|---:|---:|---:|
| Raid | 1013,35 | 1018,00 | -0,46 % |
| Donjon | 1286,85 | 1297,24 | -0,80 % |
| Trash | 1526,17 | 1528,14 | -0,13 % |
| Burst | 1314,26 | 1325,36 | -0,84 % |
| Fiery Weapon | 1006,16 | 1013,48 | -0,72 % |
| Felstriker | 1005,98 | 1012,21 | -0,62 % |
| Slayer's Crest | 1040,20 | 1044,97 | -0,46 % |
| Earthstrike | 1017,73 | 1022,46 | -0,46 % |
| Renataki | 995,92 | 1001,60 | -0,57 % |
| Darkmantle + Devilsaur | 1011,54 | 1014,76 | -0,32 % |
| Deathbringer + Felstriker | 1038,13 | 1042,19 | -0,39 % |
| Thunderfury | 1025,08 | 1029,27 | -0,41 % |

**Ensembles**, 1 000 combats. Deux pièces de Devilsaur donnent 2 % de toucher, quatre de Darkmantle rendent [20 points d’énergie](https://github.com/wowsims/forever/blob/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/common/forever/items_sets.go#L530-L581), six ajoutent 40 de puissance d’attaque.

| Pièces portées | Toucher | PA | Regains d’énergie DeltaSim | WoWSims | DPS DeltaSim | DPS WoWSims |
|---|---:|---:|---:|---:|---:|---:|
| 1 Devilsaur / 3 Darkmantle | 12,30 % | 1199 | 0,00 | 0,00 | 933,34 | 938,40 |
| 2 Devilsaur / 3 Darkmantle | 14,30 % | 1238 | 0,00 | 0,00 | 970,23 | 975,53 |
| 2 Devilsaur / 4 Darkmantle | 14,30 % | 1265 | 7,08 | 7,25 | 1013,35 | 1018,00 |
| 2 Devilsaur / 5 Darkmantle | 14,80 % | 1258 | 7,13 | 7,02 | 1003,97 | 1008,90 |
| 2 Devilsaur / 6 Darkmantle | 12,80 % | 1305 | 6,92 | 7,01 | 1007,47 | 1010,82 |
| 1 Devilsaur / 4 Darkmantle | 12,30 % | 1244 | 6,88 | 6,89 | 981,35 | 985,70 |

**Une cape à suffixe et des épaules**, 5 000 combats : ce que change la pièce, contre deux sortes de cible.

| Remplacement | Cible | DeltaSim | WoWSims |
|---|---|---:|---:|
| Imperial Red Mantle | Générique | -10,42 | -11,28 |
| Imperial Red Mantle | Draconien | -17,14 | -18,01 |
| Wanderer’s Cloak of Power | Générique | +2,20 | +2,17 |

**Le nuage de Chained Essence of Eranikus**, 1 000 combats de 180 secondes. Neuf pulsations de 140 dégâts de Nature, doublées contre un Troll ([modèle](https://github.com/wowsims/forever/blob/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/common/forever/items_trinkets.go#L408-L444)). Le DPS du nuage seul :

| Cible | DeltaSim | WoWSims |
|---|---:|---:|
| Humanoïde | 7,50 | 7,51 |
| Troll | 15,00 | 15,02 |

### Les effets passés en revue

[EFFETS.csv](EFFETS.csv) donne l’état de 391 effets de pièces et d’enchantements pour la rotation du Voleur.

| État de l’effet | Objets | Enchantements |
|---|---:|---:|
| Modélisé | 55 | 2 |
| Hors rotation : soin, défense, contrôle, tir | 299 | 9 |
| Fréquence à renseigner | 10 | 1 |
| Dégâts de l’invocation à mesurer | 9 | 0 |
| Non simulé | 6 | 0 |

**25 objets et 1 enchantement** sont encore annoncés « À vérifier » dans l’addon ([ce qu’il manque](docs/VOLEUR-CHASSEUR-PALADIN.md#les-effets-qui-ne-sont-pas-comptés)). Un effet modélisé n’est pas toujours comparé seul à la référence : quatorze le sont (`tests/c3_reference.py`).

## Limites

- Ces comparaisons portent sur des personnages choisis. Elles ne garantissent rien sur une autre combinaison, ni sur un vrai combat.
- La marge qu’affiche l’addon décrit le hasard des combats, pas les erreurs du modèle. Un petit gain peut être plus faible qu’elles, même après beaucoup de combats.
- Le personnage frappe sans arrêt, au contact, sans se déplacer hors de sa rotation, et ne meurt pas.
