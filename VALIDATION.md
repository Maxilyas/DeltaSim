# DeltaSim 0.28.0 • Comparaisons avec WoWSims Forever

DeltaSim rejoue dans le jeu les règles de [WoWSims Forever](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527), le simulateur de la communauté, à la révision `a7ab36f97602f194a3e91378d6ad7e82f8ed7527`. Ce rapport compare les deux moteurs sur les mêmes personnages et les mêmes combats. Il est écrit par `tools/package.py` à partir des fichiers de résultats de `tests/`. Tout est joué hors jeu, sous Lua 5.1 : aucune de ces valeurs n’est une mesure sur le client.

## En bref

| Classe | Cas à une cible | Écart absolu moyen | Objectif de travail | Cas à plusieurs cibles | Écart absolu moyen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Voleur | 28 | 0,17 % | 0,30 % | 14 | 0,13 % |
| Chasseur | 35 | 0,34 % | 0,50 % | 25 | 0,82 % |
| Paladin | 13 | 0,47 % | 0,50 % | 10 | 0,28 % |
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
| Vindicte | Pré-raid | 45 s | Oui | +1,15 % |
| Précision | Pré-raid | 45 s | Oui | -0,93 % |
| Survie mêlée | Arme remplacée | 180 s | Oui | -0,88 % |
| Fureur, arme à deux mains | Pré-raid | 45 s | Oui | +0,82 % |
| Précision | Torse retiré | 180 s | Oui | -0,73 % |
| Survie hybride | Pré-raid | 180 s | Non | +0,71 % |
| Vindicte | Torse retiré | 180 s | Oui | -0,70 % |
| Survie mêlée | Bijou retiré | 180 s | Oui | -0,70 % |

Quand une seule pièce change :

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
| Précision | Torse retiré | -31,18 | -26,22 | -4,96 |
| Survie mêlée | Arme remplacée | +6,74 | +9,28 | -2,54 |
| Maîtrise des bêtes | Arme remplacée | +18,89 | +21,42 | -2,54 |
| Fureur, arme à deux mains | Bottes remplacées | -0,39 | -2,79 | +2,40 |
| Armes | Arme remplacée | +9,59 | +11,93 | -2,34 |

### Durée variable

Les mêmes 94 cas avec une durée tirée à ± 5 secondes, comme l’addon le fait par défaut (`tests/varied_check.py`).

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur les changements de pièce | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Chasseur | 35 | 0,32 % | 0,95 % | 0,91 DPS | 4,71 DPS |
| Paladin | 13 | 0,34 % | 1,06 % | 1,02 DPS | 1,68 DPS |
| Guerrier | 46 | 0,20 % | 0,66 % | 0,83 DPS | 2,56 DPS |

## Combats à plusieurs cibles

Profils pré-raid avec buffs, 180 secondes, 1 à 8 cibles identiques présentes pendant tout le combat, 1 à 4 pour le Voleur. Le gain est l’écart avec le cas à une cible du même moteur. WoWSims n’a ni renforts temporaires ni pause : ces deux réglages n’ont aucune référence.

| Classe | Cas | Écart absolu moyen | Maximum | Erreur moyenne sur le gain |
| --- | ---: | ---: | ---: | ---: |
| Voleur | 14 | 0,13 % | 0,33 % | 1,22 DPS |
| Chasseur | 25 | 0,82 % | 2,14 % | 5,24 DPS |
| Paladin | 10 | 0,28 % | 0,47 % | 0,96 DPS |
| Guerrier | 15 | 0,11 % | 0,32 % | 1,66 DPS |

| Profil | Cibles | DPS DeltaSim | DPS WoWSims | Écart | Gain DeltaSim | Gain WoWSims |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mutilate · Pré-raid | 1 | 1067,53 | 1068,47 | -0,09 % | +0,00 | +0,00 |
| Mutilate · Pré-raid | 2 | 1071,65 | 1074,30 | -0,25 % | +4,12 | +5,82 |
| Mutilate · Pré-raid | 4 | 1079,92 | 1079,65 | +0,03 % | +12,39 | +11,18 |
| Combat SS · Pré-raid | 1 | 1018,97 | 1018,00 | +0,10 % | +0,00 | +0,00 |
| Combat SS · Pré-raid | 2 | 1173,53 | 1169,86 | +0,31 % | +154,56 | +151,86 |
| Combat SS · Pré-raid | 4 | 1181,06 | 1180,59 | +0,04 % | +162,09 | +162,59 |
| Backstab · Pré-raid | 1 | 956,22 | 957,10 | -0,09 % | +0,00 | +0,00 |
| Backstab · Pré-raid | 2 | 1091,51 | 1091,89 | -0,04 % | +135,29 | +134,79 |
| Backstab · Pré-raid | 4 | 1099,67 | 1102,67 | -0,27 % | +143,45 | +145,57 |
| Death Mark · Pré-raid | 1 | 1161,36 | 1160,46 | +0,08 % | +0,00 | +0,00 |
| Death Mark · Pré-raid | 2 | 1164,57 | 1163,54 | +0,09 % | +3,22 | +3,08 |
| Death Mark · Pré-raid | 4 | 1171,00 | 1171,92 | -0,08 % | +9,64 | +11,46 |
| Combat Venom · Pré-raid | 1 | 1044,89 | 1045,88 | -0,09 % | +0,00 | +0,00 |
| Combat Venom · Pré-raid | 2 | 1192,09 | 1196,08 | -0,33 % | +147,19 | +150,20 |
| Combat Venom · Pré-raid | 4 | 1199,53 | 1201,75 | -0,18 % | +154,64 | +155,87 |
| Hemo Seal Fate · Pré-raid | 1 | 1103,62 | 1103,90 | -0,02 % | +0,00 | +0,00 |
| Hemo Seal Fate · Pré-raid | 2 | 1107,16 | 1106,76 | +0,04 % | +3,54 | +2,86 |
| Hemo Seal Fate · Pré-raid | 4 | 1114,25 | 1114,29 | -0,00 % | +10,62 | +10,40 |
| Death Mark + SnD · Pré-raid | 1 | 1159,27 | 1159,31 | -0,00 % | +0,00 | +0,00 |
| Death Mark + SnD · Pré-raid | 2 | 1162,64 | 1162,40 | +0,02 % | +3,37 | +3,08 |
| Death Mark + SnD · Pré-raid | 4 | 1169,38 | 1170,37 | -0,08 % | +10,11 | +11,06 |
| Précision | 1 | 642,68 | 641,86 | +0,13 % | +0,00 | +0,00 |
| Précision | 2 | 664,98 | 672,21 | -1,08 % | +22,30 | +30,36 |
| Précision | 3 | 702,44 | 710,54 | -1,14 % | +59,77 | +68,68 |
| Précision | 4 | 728,56 | 722,53 | +0,83 % | +85,88 | +80,68 |
| Précision | 5 | 745,29 | 738,87 | +0,87 % | +102,62 | +97,01 |
| Précision | 8 | 795,63 | 786,32 | +1,18 % | +152,95 | +144,47 |
| Maîtrise des bêtes | 1 | 708,10 | 708,30 | -0,03 % | +0,00 | +0,00 |
| Maîtrise des bêtes | 2 | 723,33 | 721,99 | +0,19 % | +15,22 | +13,69 |
| Maîtrise des bêtes | 3 | 759,51 | 753,75 | +0,76 % | +51,41 | +45,45 |
| Maîtrise des bêtes | 4 | 765,28 | 761,53 | +0,49 % | +57,18 | +53,23 |
| Maîtrise des bêtes | 5 | 781,13 | 775,68 | +0,70 % | +73,02 | +67,39 |
| Maîtrise des bêtes | 8 | 828,68 | 821,85 | +0,83 % | +120,58 | +113,56 |
| Survie distance | 1 | 528,38 | 528,42 | -0,01 % | +0,00 | +0,00 |
| Survie distance | 2 | 554,96 | 552,95 | +0,36 % | +26,58 | +24,53 |
| Survie distance | 3 | 591,92 | 588,00 | +0,67 % | +63,53 | +59,59 |
| Survie distance | 4 | 607,18 | 605,90 | +0,21 % | +78,80 | +77,49 |
| Survie distance | 5 | 625,34 | 622,30 | +0,49 % | +96,96 | +93,88 |
| Survie distance | 8 | 680,40 | 678,18 | +0,33 % | +152,01 | +149,77 |
| Survie mêlée | 1 | 601,46 | 603,37 | -0,32 % | +0,00 | +0,00 |
| Survie mêlée | 2 | 601,76 | 606,92 | -0,85 % | +0,30 | +3,55 |
| Survie mêlée | 3 | 616,60 | 620,53 | -0,63 % | +15,15 | +17,16 |
| Survie mêlée | 4 | 628,58 | 632,56 | -0,63 % | +27,12 | +29,19 |
| Survie mêlée | 5 | 661,79 | 662,84 | -0,16 % | +60,33 | +59,47 |
| Survie mêlée | 8 | 730,21 | 731,63 | -0,19 % | +128,75 | +128,26 |
| Survie hybride | 1 | 630,82 | 628,62 | +0,35 % | +0,00 | +0,00 |
| Survie hybride | 2 | 673,65 | 667,92 | +0,86 % | +42,83 | +39,31 |
| Survie hybride | 3 | 723,81 | 712,86 | +1,54 % | +92,99 | +84,24 |
| Survie hybride | 4 | 738,53 | 729,47 | +1,24 % | +107,71 | +100,85 |
| Survie hybride | 5 | 783,36 | 767,41 | +2,08 % | +152,54 | +138,79 |
| Survie hybride | 8 | 883,87 | 865,33 | +2,14 % | +253,05 | +236,71 |
| Vindicte | 1 | 634,63 | 633,12 | +0,24 % | +0,00 | +0,00 |
| Vindicte | 2 | 667,54 | 665,58 | +0,29 % | +32,90 | +32,46 |
| Vindicte | 3 | 700,51 | 697,85 | +0,38 % | +65,88 | +64,73 |
| Vindicte | 4 | 733,50 | 730,42 | +0,42 % | +98,87 | +97,30 |
| Vindicte | 5 | 740,87 | 739,45 | +0,19 % | +106,24 | +106,33 |
| Vindicte | 8 | 762,74 | 759,17 | +0,47 % | +128,11 | +126,05 |
| Horion sacré | 1 | 562,19 | 560,87 | +0,24 % | +0,00 | +0,00 |
| Horion sacré | 2 | 592,66 | 592,23 | +0,07 % | +30,47 | +31,36 |
| Horion sacré | 3 | 623,11 | 621,41 | +0,27 % | +60,92 | +60,54 |
| Horion sacré | 4 | 653,59 | 651,31 | +0,35 % | +91,40 | +90,44 |
| Horion sacré | 5 | 659,74 | 657,91 | +0,28 % | +97,55 | +97,04 |
| Horion sacré | 8 | 678,13 | 678,36 | -0,03 % | +115,94 | +117,49 |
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
| Chasseur | 35 | 0,34 % | 0,93 % | 1,34 DPS |
| Paladin | 13 | 0,47 % | 1,15 % | 1,29 DPS |
| Guerrier | 46 | 0,20 % | 0,82 % | 0,89 DPS |

Les caractéristiques avant le combat sont les mêmes dans les 94 cas.

### Une pièce changée

La tenue pré-raid avec buffs, sur 180 secondes. Une seule pièce change, et garde l’enchantement de celle qu’elle remplace. Les deux moteurs donnent le même sens dans **40 cas sur 40**.

| Rotation | Modification | Gain DeltaSim | Gain WoWSims | Différence en DPS |
| --- | --- | ---: | ---: | ---: |
| Précision | Arme remplacée | +19,79 | +20,67 | -0,88 |
| Précision | Bijou retiré | -10,45 | -10,92 | +0,48 |
| Précision | Torse retiré | -31,18 | -26,22 | -4,96 |
| Maîtrise des bêtes | Arme remplacée | +18,89 | +21,42 | -2,54 |
| Maîtrise des bêtes | Bijou retiré | -9,77 | -10,13 | +0,36 |
| Maîtrise des bêtes | Torse retiré | -40,01 | -40,11 | +0,10 |
| Survie distance | Arme remplacée | +20,00 | +18,17 | +1,82 |
| Survie distance | Bijou retiré | -9,86 | -9,12 | -0,74 |
| Survie distance | Torse retiré | -32,03 | -32,91 | +0,88 |
| Survie mêlée | Arme remplacée | +6,74 | +9,28 | -2,54 |
| Survie mêlée | Bijou retiré | -14,57 | -13,33 | -1,24 |
| Survie mêlée | Torse retiré | -27,31 | -26,29 | -1,02 |
| Survie hybride | Arme remplacée | +9,90 | +9,60 | +0,30 |
| Survie hybride | Bijou retiré | -15,54 | -15,18 | -0,35 |
| Survie hybride | Torse retiré | -38,74 | -40,64 | +1,89 |
| Vindicte | Arme remplacée | +20,45 | +21,73 | -1,29 |
| Vindicte | Bijou retiré | -13,24 | -12,63 | -0,61 |
| Vindicte | Torse retiré | -30,28 | -28,12 | -2,16 |
| Horion sacré | Arme remplacée | +22,67 | +24,24 | -1,57 |
| Horion sacré | Bijou retiré | -8,31 | -6,23 | -2,08 |
| Horion sacré | Torse retiré | -10,71 | -10,72 | +0,01 |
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
| Maîtrise des bêtes | Pré-raid | 180 s | Non | 580,42 | 578,04 | +0,41 % |
| Maîtrise des bêtes | Pré-raid | 180 s | Oui | 708,48 | 708,30 | +0,03 % |
| Maîtrise des bêtes | Phase 1 | 180 s | Oui | 845,58 | 847,54 | -0,23 % |
| Maîtrise des bêtes | Pré-raid | 45 s | Oui | 928,30 | 933,43 | -0,55 % |
| Maîtrise des bêtes | Arme remplacée | 180 s | Oui | 727,36 | 729,72 | -0,32 % |
| Maîtrise des bêtes | Bijou retiré | 180 s | Oui | 698,71 | 698,17 | +0,08 % |
| Maîtrise des bêtes | Torse retiré | 180 s | Oui | 668,47 | 668,19 | +0,04 % |
| Survie distance | Pré-raid | 180 s | Non | 403,50 | 404,45 | -0,23 % |
| Survie distance | Pré-raid | 180 s | Oui | 527,33 | 528,42 | -0,20 % |
| Survie distance | Phase 1 | 180 s | Oui | 657,19 | 656,23 | +0,15 % |
| Survie distance | Pré-raid | 45 s | Oui | 741,34 | 743,68 | -0,31 % |
| Survie distance | Arme remplacée | 180 s | Oui | 547,33 | 546,59 | +0,14 % |
| Survie distance | Bijou retiré | 180 s | Oui | 517,47 | 519,29 | -0,35 % |
| Survie distance | Torse retiré | 180 s | Oui | 495,30 | 495,50 | -0,04 % |
| Survie mêlée | Pré-raid | 180 s | Non | 430,65 | 431,20 | -0,13 % |
| Survie mêlée | Pré-raid | 180 s | Oui | 600,50 | 603,37 | -0,48 % |
| Survie mêlée | Phase 1 | 180 s | Oui | 698,01 | 702,66 | -0,66 % |
| Survie mêlée | Pré-raid | 45 s | Oui | 862,66 | 866,07 | -0,39 % |
| Survie mêlée | Arme remplacée | 180 s | Oui | 607,24 | 612,65 | -0,88 % |
| Survie mêlée | Bijou retiré | 180 s | Oui | 585,94 | 590,04 | -0,70 % |
| Survie mêlée | Torse retiré | 180 s | Oui | 573,20 | 577,09 | -0,67 % |
| Survie hybride | Pré-raid | 180 s | Non | 424,48 | 421,50 | +0,71 % |
| Survie hybride | Pré-raid | 180 s | Oui | 629,36 | 628,62 | +0,12 % |
| Survie hybride | Phase 1 | 180 s | Oui | 801,18 | 798,90 | +0,29 % |
| Survie hybride | Pré-raid | 45 s | Oui | 917,64 | 913,69 | +0,43 % |
| Survie hybride | Arme remplacée | 180 s | Oui | 639,26 | 638,21 | +0,16 % |
| Survie hybride | Bijou retiré | 180 s | Oui | 613,82 | 613,43 | +0,06 % |
| Survie hybride | Torse retiré | 180 s | Oui | 590,61 | 587,98 | +0,45 % |
| Vindicte | Pré-raid | 180 s | Non | 390,53 | 392,94 | -0,61 % |
| Vindicte | Pré-raid | 180 s | Oui | 631,06 | 633,12 | -0,32 % |
| Vindicte | Phase 1 | 180 s | Oui | 700,84 | 702,54 | -0,24 % |
| Vindicte | Pré-raid | 45 s | Oui | 761,07 | 752,44 | +1,15 % |
| Vindicte | Arme remplacée | 180 s | Oui | 651,51 | 654,85 | -0,51 % |
| Vindicte | Bijou retiré | 180 s | Oui | 617,82 | 620,49 | -0,43 % |
| Vindicte | Torse retiré | 180 s | Oui | 600,79 | 605,00 | -0,70 % |
| Horion sacré | Pré-raid | 180 s | Non | 356,09 | 358,44 | -0,65 % |
| Horion sacré | Pré-raid | 180 s | Oui | 563,35 | 560,87 | +0,44 % |
| Horion sacré | Pré-raid | 45 s | Oui | 673,01 | 670,52 | +0,37 % |
| Horion sacré | Arme remplacée | 180 s | Oui | 586,02 | 585,11 | +0,15 % |
| Horion sacré | Bijou retiré | 180 s | Oui | 555,04 | 554,64 | +0,07 % |
| Horion sacré | Torse retiré | 180 s | Oui | 552,64 | 550,15 | +0,45 % |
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
| Araignée | 165,03 | 164,19 | +0,51 % | -0,14 % |
| Charognard | 190,09 | 190,70 | -0,32 % | -0,01 % |
| Chauve-souris | 162,31 | 162,95 | -0,39 % | -0,20 % |
| Chien du Magma | 204,55 | 203,83 | +0,35 % | -0,19 % |
| Crabe | 181,18 | 181,00 | +0,10 % | +0,28 % |
| Crocilisque | 152,06 | 152,66 | -0,40 % | -0,38 % |
| Félin | 211,17 | 210,87 | +0,14 % | +0,27 % |
| Gorille | 155,59 | 155,60 | -0,01 % | -0,07 % |
| Haut-trotteur | 150,89 | 151,49 | -0,40 % | -0,31 % |
| Hyène | 152,51 | 152,66 | -0,10 % | -0,26 % |
| Loup | 161,85 | 160,84 | +0,63 % | +0,18 % |
| Oiseau de proie | 202,94 | 202,66 | +0,14 % | +0,09 % |
| Ours | 174,35 | 174,89 | -0,31 % | +0,11 % |
| Raptor | 209,18 | 209,43 | -0,11 % | -0,23 % |
| Renard | 156,35 | 155,58 | +0,49 % | +0,31 % |
| Sanglier | 138,08 | 137,88 | +0,15 % | -0,06 % |
| Scorpide | 176,92 | 177,14 | -0,13 % | +0,26 % |
| Serpent des vents | 197,60 | 197,56 | +0,02 % | -0,12 % |
| Tortue | 137,67 | 137,96 | -0,21 % | -0,02 % |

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

Avec le [moteur du Voleur](https://github.com/wowsims/forever/tree/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/rogue) et sa [rotation par défaut](https://github.com/wowsims/forever/blob/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/ui/specs/rogue/dps/apls/default.apl.json). Sur 28 profils, l’écart absolu moyen est de **0,17 %**, le maximum de **0,70 %** et l’écart signé moyen de -0,07 %.

| Profil | WoWSims sans raid | DeltaSim sans raid | Écart | WoWSims raid | DeltaSim raid | Écart |
|---|---:|---:|---:|---:|---:|---:|
| Mutilate · Pré-raid | 675,76 | 675,64 | -0,02 % | 1068,47 | 1066,45 | -0,19 % |
| Mutilate · BiS | 743,78 | 741,66 | -0,28 % | 1153,36 | 1152,09 | -0,11 % |
| Combat SS · Pré-raid | 592,02 | 592,72 | +0,12 % | 1018,00 | 1016,80 | -0,12 % |
| Combat SS · BiS | 686,30 | 684,92 | -0,20 % | 1152,87 | 1154,43 | +0,14 % |
| Backstab · Pré-raid | 598,26 | 597,30 | -0,16 % | 957,10 | 958,34 | +0,13 % |
| Backstab · BiS | 665,08 | 665,94 | +0,13 % | 1066,87 | 1067,19 | +0,03 % |
| Death Mark · Pré-raid | 705,27 | 703,53 | -0,25 % | 1160,46 | 1162,39 | +0,17 % |
| Death Mark · BiS | 795,80 | 793,16 | -0,33 % | 1278,29 | 1279,52 | +0,10 % |
| Combat Venom · Pré-raid | 625,12 | 624,26 | -0,14 % | 1045,88 | 1045,60 | -0,03 % |
| Combat Venom · BiS | 714,06 | 714,35 | +0,04 % | 1167,29 | 1170,59 | +0,28 % |
| Hemo Seal Fate · Pré-raid | 657,92 | 658,99 | +0,16 % | 1103,90 | 1104,75 | +0,08 % |
| Hemo Seal Fate · BiS | 731,82 | 731,77 | -0,01 % | 1203,93 | 1204,87 | +0,08 % |
| Death Mark + SnD · Pré-raid | 694,29 | 689,43 | -0,70 % | 1159,31 | 1156,57 | -0,24 % |
| Death Mark + SnD · BiS | 784,31 | 780,37 | -0,50 % | 1272,33 | 1271,19 | -0,09 % |

- Voleur humain de niveau 60, de dos face à une cible de niveau 63, 3 731 d’armure, 180 ± 5 secondes. Dans les deux séries, la cible subit Fracasser armure, Malédiction de témérité, Malédiction des éléments et Don d’Arthas, et les deux armes portent Poison instantané VI et Poison mortel IV, répartis selon le profil. La série « raid » ajoute les améliorations, les consommables et deux pierres à aiguiser.
- Les douze premiers profils suivent les [ensembles publiés](https://github.com/wowsims/forever/blob/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/ui/specs/rogue/dps/presets.ts). Les deux variantes Death Mark + SnD associent les talents avec Débiter aux équipements Hemorrhage, et ont été jouées dans les deux moteurs.
- Onze caractéristiques sont vérifiées sur chaque profil, à 0,00001 près.

### Une pièce ou un ensemble à la fois

Toutes ces séries partent du profil Combat pré-raid en conditions de raid.

**Butin**, 2 000 combats par moteur. Les armes sans Croisé sont des témoins : l’addon garde toujours l’enchantement porté. L’écart le plus grand entre les deux gains est de 2,10 DPS. Sur Deathbringer avec Croisé en main gauche, la référence elle-même n’est précise qu’à 2,40 DPS près.

| Configuration | DPS WoWSims | DPS DeltaSim | Gain WoWSims | Gain DeltaSim et marge |
|---|---:|---:|---:|---:|
| Combat SS pré-raid | 1017,03 | 1017,77 | +0,00 | +0,00 ± 0,00 |
| Deathbringer en main droite | 1030,55 | 1030,20 | +13,52 | +12,43 ± 0,99 |
| Deathbringer en main gauche | 1007,57 | 1006,20 | -9,46 | -11,56 ± 1,29 |
| Deathbringer avec Croisé en main droite | 1052,48 | 1052,29 | +35,45 | +34,52 ± 0,96 |
| Deathbringer avec Croisé en main gauche | 1016,76 | 1018,16 | -0,27 | +0,39 ± 1,29 |
| Band of Fallen Ambition en anneau 1 | 1025,05 | 1024,38 | +8,03 | +6,61 ± 0,37 |
| Band of Fallen Ambition en anneau 2 | 1028,89 | 1028,23 | +11,87 | +10,46 ± 0,31 |

**Combats courts et effets**, 1 000 combats. Les quatre premières lignes durent 180, 45, 15 et 30 secondes. L’écart absolu moyen est de 0,22 %, le maximum de 0,77 %.

| Configuration | DeltaSim | WoWSims | Écart |
|---|---:|---:|---:|
| Raid | 1016,69 | 1018,00 | -0,13 % |
| Donjon | 1293,11 | 1297,24 | -0,32 % |
| Trash | 1525,51 | 1528,14 | -0,17 % |
| Burst | 1315,19 | 1325,36 | -0,77 % |
| Fiery Weapon | 1009,50 | 1013,48 | -0,39 % |
| Felstriker | 1009,10 | 1012,21 | -0,31 % |
| Slayer's Crest | 1043,80 | 1044,97 | -0,11 % |
| Earthstrike | 1021,33 | 1022,46 | -0,11 % |
| Renataki | 1000,55 | 1001,60 | -0,11 % |
| Darkmantle + Devilsaur | 1014,70 | 1014,76 | -0,01 % |
| Deathbringer + Felstriker | 1041,40 | 1042,19 | -0,08 % |
| Thunderfury | 1027,80 | 1029,27 | -0,14 % |

**Ensembles**, 1 000 combats. Deux pièces de Devilsaur donnent 2 % de toucher, quatre de Darkmantle rendent [20 points d’énergie](https://github.com/wowsims/forever/blob/a7ab36f97602f194a3e91378d6ad7e82f8ed7527/sim/common/forever/items_sets.go#L530-L581), six ajoutent 40 de puissance d’attaque.

| Pièces portées | Toucher | PA | Regains d’énergie DeltaSim | WoWSims | DPS DeltaSim | DPS WoWSims |
|---|---:|---:|---:|---:|---:|---:|
| 1 Devilsaur / 3 Darkmantle | 12,30 % | 1199 | 0,00 | 0,00 | 935,42 | 938,40 |
| 2 Devilsaur / 3 Darkmantle | 14,30 % | 1238 | 0,00 | 0,00 | 972,47 | 975,53 |
| 2 Devilsaur / 4 Darkmantle | 14,30 % | 1265 | 7,07 | 7,25 | 1016,69 | 1018,00 |
| 2 Devilsaur / 5 Darkmantle | 14,80 % | 1258 | 7,13 | 7,02 | 1007,01 | 1008,90 |
| 2 Devilsaur / 6 Darkmantle | 12,80 % | 1305 | 6,92 | 7,01 | 1010,61 | 1010,82 |
| 1 Devilsaur / 4 Darkmantle | 12,30 % | 1244 | 6,88 | 6,89 | 983,57 | 985,70 |

**Une cape à suffixe et des épaules**, 5 000 combats : ce que change la pièce, contre deux sortes de cible.

| Remplacement | Cible | DeltaSim | WoWSims |
|---|---|---:|---:|
| Imperial Red Mantle | Générique | -10,45 | -11,28 |
| Imperial Red Mantle | Draconien | -17,18 | -18,01 |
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
